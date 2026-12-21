"""Değerlendirme (LLM-as-a-judge): outputs/ içindeki raporları ölçer.

    python evaluate.py                      # outputs/ içindeki tüm raporlar
    python evaluate.py --topic "retrieval augmented generation evaluation"
    python evaluate.py --sample 20          # + elle kontrol için 20 rastgele hakem kararı (B3)

Ölçülen metrikler (her rapor için):
  - Halüsinasyon oranı : hiçbir kaynakta dayanağı olmayan iddia / tüm olgusal iddialar
  - Atıf doğruluğu     : atıf yaptığı makale tarafından desteklenen iddia / atıflı olgusal iddialar
                         (listede olmayan paper_id'ye atıf otomatik olarak yanlış sayılır)
  - *_strict           : aynı ölçü, ama kısmen desteklenen ("partial") iddialar doğru sayılmaz
  - Kapsama            : raporda geçen referans bilgi / referans cevaptaki tüm bilgiler; kısmen geçen = 0.5
                         (eval/reference_<konu>.md varsa)
  - Süre, LLM çağrısı  : main.py / baseline.py'nin kaydettiği .json'dan

Nasıl çalışır:
  1. Rapor yerel olarak iddialara bölünür (cümleler, madde işaretleri, karşılaştırma tablosu satırları). Kota yemez.
  2. Her iddia için makalelerin ORİJİNAL PDF metninden (ChromaDB, kind="text") en yakın parçalar bulunur.
     Vision çıktısı kanıt olarak KULLANILMAZ: hakem sistemin kendi ara çıktısıyla değil, kaynakla karşılaştırmalı.
     Anlamca arama sayıları kaçırabildiği için, iddiadaki sayıların geçtiği parçalar da eklenir.
  3. Hakem LLM iddiaları küçük gruplar hâlinde (CLAIM_BATCH), referans bilgileri ayrı isteklerle puanlar ve her
     "var" kararı için rapordan birebir alıntı verir; alıntı raporda yoksa bilgi "geçmiyor" sayılır.
     (İlk sürüm her şeyi tek istekte soruyordu ve hakem hemen her şeye "evet" diyordu.)
     Tam desteklenmiyor görünen iddialar, çok daha geniş bir kanıt setiyle ikinci kez kontrol edilir; böylece arama doğru
     parçayı kaçırdığı için iddia haksız yere "uydurma" sayılmaz.
     Hakemin güvenilirliği: python scripts/judge_selftest.py (bilerek bozulmuş cümleler).
  4. Hakem kararları eval/judgments/ altına kaydedilir. Rapor değişmedikçe tekrar istek atılmaz (--force ile zorlanır).

Çıktılar:
  results/results.csv        her rapor için bir satır
  results/summary.csv        strateji başına ortalama (konular üzerinden)
  eval/judge_check.csv       (--sample ile) elle kontrol formu: "human_agrees" sütununu siz doldurursunuz
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import random
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal

from langchain_core.callbacks import UsageMetadataCallbackHandler
from pydantic import BaseModel, Field

from litagent import cache, llm
from litagent.config import LLM_FAST_MODEL, LLM_MODEL, OUTPUT_DIR, ROOT
from litagent.schemas import Paper
from litagent.tools import pdf_tool, rag_store
from litagent.tools.arxiv_tool import download_pdf

EVAL_DIR = ROOT / "eval"
JUDGE_DIR = EVAL_DIR / "judgments"
RESULTS_DIR = ROOT / "results"
for d in (JUDGE_DIR, RESULTS_DIR):
    d.mkdir(parents=True, exist_ok=True)

ID_RE = re.compile(r"\d{4}\.\d{4,5}")
EVIDENCE_PER_CITED_PAPER = 3   # atıf yapılan her makaleden kaç parça (anlamca en yakın)
EVIDENCE_BY_NUMBER = 2         # iddiadaki sayıların en çok geçtiği kaç parça (atıf yapılan makale başına)
EVIDENCE_FROM_ALL = 2          # (yanlış atıfı yakalamak için) tüm makalelerden kaç parça
CLAIM_BATCH = 5                # tek istekte kaç iddia
RECHECK = {"cited": 8, "terms": 6, "every": 4}   # ikinci kontrolde kaç parça: anlamca / sayı ve özel ada göre / tüm makalelerden
FACT_BATCH = 10                # tek istekte kaç referans bilgi
WORKERS = 6                    # aynı anda kaç hakem isteği
JUDGE_FAST = os.getenv("JUDGE_FAST", "1") == "1"   # 1: hızlı (ucuz) model. 0: ana model, çok daha pahalı; ekipçe karar verilmeden kullanmayın
JUDGE_VERSION = 3              # hakem yöntemi değişince artır: eski kararlar yeniden üretilir

CLAIM_SYSTEM = """You are a strict fact-checker for scientific literature reviews. You get numbered CLAIMS from a
generated review. Each claim has its own EVIDENCE: excerpts of the ORIGINAL PDF text. Table text may be garbled by
PDF extraction (cells run together); match rows and columns carefully.

Some claims contain errors (a changed number, a wrong model/dataset name, a swapped direction, the wrong paper).
Work through each claim separately:
1. details: list every checkable detail (each number, name, comparison) and say for each: found / differs / not found.
2. factual: false only if the claim states nothing checkable about the papers (pure structure or generic opinion).
3. any_support, using ALL evidence: "yes" = every detail is found; "partial" = the main point is found but at least one
   detail differs or is not found; "no" = the main point is contradicted or not found, or its key number is wrong.
4. cited_support: same scale, using ONLY evidence from the paper(s) cited in the claim; "n/a" if it cites no paper.
   If the finding belongs to another paper than the cited one, this is "no".
5. evidence_ids: the excerpts you relied on.
Rounding is fine. Do NOT use outside knowledge. Do not give the benefit of the doubt."""

FACT_SYSTEM = """You check whether a REVIEW contains given FACTS. The facts may be in Turkish; the review is in English.
For each fact, first search the review for the sentence that states it and copy it VERBATIM into quote
(a contiguous span of at most 30 words; empty string if there is none). Then decide:
- "yes": the review states the fact's main information, including its key number(s) if the fact is about numbers;
- "partial": the review states part of it, e.g. the finding without the number, or only one of several findings;
- "no": the review does not state it. Being about the same paper or topic is NOT enough.
Most reviews are short and miss many facts, so "no" is a normal answer. Never infer: it must be written there."""


class ClaimVerdict(BaseModel):
    claim_id: int
    details: str = Field(description="each checkable detail: found / differs / not found")
    factual: bool
    any_support: Literal["yes", "partial", "no"]
    cited_support: Literal["yes", "partial", "no", "n/a"]
    evidence_ids: list[int] = Field(default_factory=list)


class ClaimJudgment(BaseModel):
    claims: list[ClaimVerdict]


class FactVerdict(BaseModel):
    fact_id: int
    quote: str = Field(description="verbatim span from the review, or empty")
    covered: Literal["yes", "partial", "no"]


class FactJudgment(BaseModel):
    facts: list[FactVerdict]


# ---------------------------------------------------------------- 1. raporu iddialara böl

def split_claims(report: str) -> list[str]:
    body = report.split("\n## References")[0]
    claims, table_header_seen = [], False
    for raw in body.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            table_header_seen = False
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):  # |---|---| ayırıcı satırı
                continue
            if not table_header_seen:  # tablonun ilk satırı başlıktır
                table_header_seen = True
                continue
            claims.append(" | ".join(c for c in cells if c))
            continue
        table_header_seen = False
        line = re.sub(r"^([-*+]|\d+[.)])\s+", "", line)        # madde işareti
        line = re.sub(r"[*_`]{1,3}", "", line)                    # Markdown vurgusu
        # cümlelere böl (ondalıklar ve "vs.", "e.g." gibi kısaltmalar bölünmez)
        for s in re.split(r"(?<=[.!?])(?<!vs\.)(?<!e\.g\.)(?<!i\.e\.)(?<!al\.)(?<!cf\.)\s+(?=[A-Z\[(])", line):
            if len(s.split()) >= 5:
                claims.append(s.strip())
    return claims


def citations(claim: str) -> list[str]:
    ids = []
    for group in re.findall(r"\[([^\]]+)\]", claim):
        ids += ID_RE.findall(group)
    return list(dict.fromkeys(ids))


# ---------------------------------------------------------------- 2. kanıt (orijinal PDF metni)

def papers_of(meta: dict) -> dict[str, Paper]:
    out = {}
    for f in glob.glob(str(cache.CACHE_DIR / f"search_{cache.slug(meta['topic'])}_*.json")):
        for p in json.loads(Path(f).read_text(encoding="utf-8"))["papers"]:
            out[p["paper_id"]] = Paper(**p)
    return out


def ensure_indexed(meta: dict) -> None:
    """Başka bilgisayarda üretilmiş raporlar için: makalenin PDF metni ChromaDB'de yoksa indeksle (kota yemez)."""
    missing = [pid for pid in meta["papers"] if not rag_store.has_paper(pid)]
    if not missing:
        return
    papers = papers_of(meta)
    for pid in missing:
        if pid not in papers:
            print(f"  ! {pid} için arama cache'i yok; bu makalenin kanıtı eksik kalacak")
            continue
        p = download_pdf(papers[pid])
        rag_store.index_chunks(pid, pdf_tool.chunk_pages(pdf_tool.extract_pages(p.pdf_path)))
        print(f"  {pid} PDF metni indekslendi")


def numbers(text: str) -> set[str]:
    """Metindeki sayılar (arXiv kimlikleri hariç; tek haneliler ayırt edici olmadığı için alınmaz)."""
    text = re.sub(ID_RE, " ", text).replace(",", "")
    return {n for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", text) if len(n) > 1}


def has_number(n: str, text: str) -> bool:
    n = n.lstrip("0") if n.startswith("0.") else n   # bazı makaleler 0.897 yerine .897 yazıyor
    return re.search(rf"(?<![\d.]){re.escape(n)}(?!\d)", text) is not None or (
        n.startswith(".") and re.search(rf"(?<!\d)0?{re.escape(n)}(?!\d)", text) is not None)


def terms(text: str) -> set[str]:
    """Ayırt edici özel adlar: SimpleQA, MGTR, GPT-4o, F2 gibi (en az iki büyük harf veya harf+rakam)."""
    words = re.findall(r"[A-Za-z][\w\-]*\w", re.sub(ID_RE, " ", text))
    return {w.lower() for w in words if sum(ch.isupper() for ch in w) > 1 or re.search(r"\d", w)}


def build_evidence(claims: list[str], paper_ids: list[str], wide: bool = False):
    n_cited, n_match, n_all = ((RECHECK["cited"], RECHECK["terms"], RECHECK["every"]) if wide
                               else (EVIDENCE_PER_CITED_PAPER, EVIDENCE_BY_NUMBER, EVIDENCE_FROM_ALL))
    pool, key_to_id, per_claim = [], {}, []
    chunks = [{**c, "plain": c["text"].replace(",", ""), "low": c["text"].lower()} for c in rag_store.text_chunks(paper_ids)]

    def add(hit):
        key = (hit["paper_id"], hit["text"][:200])
        if key not in key_to_id:
            key_to_id[key] = len(pool) + 1
            pool.append({"id": key_to_id[key], "paper_id": hit["paper_id"], "page": hit["page"], "text": hit["text"]})
        return key_to_id[key]

    for c in claims:
        ids, nums, names = [], numbers(c), terms(c) if wide else set()
        cited = [x for x in citations(c) if x in paper_ids]
        for pid in cited:
            ids += [add(h) for h in rag_store.retrieve(c, paper_id=pid, k=n_cited, kind="text")]
        k_all = n_all if cited else n_cited + 1
        ids += [add(h) for h in rag_store.retrieve(c, paper_ids=paper_ids, k=k_all, kind="text")]
        for pid in cited or [None]:   # sayıların (ikinci kontrolde özel adların da) birebir geçtiği parçalar
            own = [h for h in chunks if pid in (None, h["paper_id"])]
            found = {n: {i for i, h in enumerate(own) if has_number(n, h["plain"])} for n in nums}
            found |= {w: {i for i, h in enumerate(own) if w in h["low"]} for w in names}
            if not wide:
                score = [sum(i in f for f in found.values()) for i in range(len(own))]
            else:   # az yerde geçen sayı/ad daha ayırt edici
                score = [sum(1 / len(f) for f in found.values() if i in f) for i in range(len(own))]
            best = sorted((i for i in range(len(own)) if score[i]), key=lambda i: -score[i])[:n_match]
            ids += [add(own[i]) for i in best]
        per_claim.append(sorted(set(ids)))
    return pool, per_claim


# ---------------------------------------------------------------- 3. hakem istekleri

def batches(items: list, size: int) -> list[list]:
    return [items[i:i + size] for i in range(0, len(items), size)]


def ask_all(fn, groups: list[list]) -> dict[int, object]:
    """Grupları aynı anda sorar; cevapsız kalan maddeleri bir kez daha sorar. Sonuç: {madde_no: karar}."""
    out = {}
    for _ in range(2):
        groups = [[x for x in g if x[0] not in out] for g in groups]
        groups = [g for g in groups if g]
        with ThreadPoolExecutor(WORKERS) as ex:
            for g, res in zip(groups, ex.map(fn, groups)):
                wanted = {x[0] for x in g}
                out.update({k: v for k, v in res.items() if k in wanted})
    return out


def judge_claims(claims: list[str], paper_ids: list[str], wide: bool = False) -> tuple[dict[int, ClaimVerdict], list[dict]]:
    pool, per_claim = build_evidence(claims, paper_ids, wide)
    by_id = {e["id"]: e for e in pool}

    def ask(group):
        txt = "\n\n----\n\n".join(
            f"CLAIM {i}: {c}\n\nEVIDENCE for claim {i}:\n"
            + "\n\n".join(f"E{x} [{by_id[x]['paper_id']} p.{by_id[x]['page']}]: {by_id[x]['text']}" for x in per_claim[i - 1])
            for i, c in group)
        r: ClaimJudgment = llm.structured(ClaimJudgment, CLAIM_SYSTEM, txt, fast=JUDGE_FAST)
        texts = dict(group)
        for v in r.claims:   # dayandığı parçaların hiçbiri atıf yapılan makaleden değilse atıf yanlıştır
            used = {by_id[e]["paper_id"] for e in v.evidence_ids if e in by_id}
            cited = set(citations(texts.get(v.claim_id, "")))
            if v.cited_support in ("yes", "partial") and cited and used and not used & cited:
                v.cited_support = "no"
        return {v.claim_id: v for v in r.claims}

    return ask_all(ask, batches(list(enumerate(claims, start=1)), CLAIM_BATCH)), pool


def needs_recheck(claim: str, factual, any_support, cited_support) -> bool:
    return bool(factual) and (any_support != "yes" or (bool(citations(claim)) and cited_support != "yes"))


def recheck_claims(claims: dict[int, str], meta: dict) -> dict[int, ClaimVerdict]:
    """Verilen iddiaları geniş kanıt setiyle yeniden kontrol eder."""
    if not claims:
        return {}
    keys = list(claims)
    verdicts, _ = judge_claims([claims[k] for k in keys], meta["papers"], wide=True)
    return {keys[i - 1]: v for i, v in verdicts.items()}


def squash(s: str) -> str:
    return re.sub(r"[\W_]+", "", s).lower()


def judge_facts(facts: list[str], report: str) -> dict[int, FactVerdict]:
    body = report.split("\n## References")[0]
    flat = squash(body)

    def ask(group):
        txt = f"REVIEW:\n{body}\n\nFACTS:\n" + "\n".join(f"F{i}: {f}" for i, f in group)
        r: FactJudgment = llm.structured(FactJudgment, FACT_SYSTEM, txt, fast=JUDGE_FAST)
        for v in r.facts:  # alıntı raporda gerçekten yoksa karar geçersiz
            parts = [squash(x) for x in re.split(r"\.\.\.|…", v.quote)]
            if v.covered != "no" and not (any(parts) and all(x in flat for x in parts)):
                v.covered = "no"
        return {v.fact_id: v for v in r.facts}

    return ask_all(ask, batches(list(enumerate(facts, start=1)), FACT_BATCH))


# ---------------------------------------------------------------- referans cevaplar (elle yazılan)

def load_reference_facts(topic: str) -> list[str]:
    path = EVAL_DIR / f"reference_{cache.slug(topic)}.md"
    if not path.exists():
        return []
    facts, current = [], ""
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        m = re.match(r"^\[(\d{4}\.\d{4,5})\]", line)
        if m:
            current = m.group(1)
        elif line.upper().startswith("MAKALELER ARASI"):
            current = "comparison"
        elif line.startswith("- "):
            text = line[2:].strip()
            value = text.split(":", 1)[-1].strip()
            if value and value not in ("...", "-"):
                facts.append(f"[{current}] {text}" if current else text)
    return facts


# ---------------------------------------------------------------- 4. bir raporu puanla

def judge(name: str, report: str, meta: dict, force: bool) -> dict:
    digest = hashlib.sha1(report.encode("utf-8")).hexdigest()
    facts = load_reference_facts(meta["topic"])
    model = LLM_FAST_MODEL if JUDGE_FAST else LLM_MODEL
    path = JUDGE_DIR / f"{name}.json"
    old_rows, old_facts, first_model = {}, {}, model
    if path.exists() and not force:
        saved = json.loads(path.read_text(encoding="utf-8"))
        if saved["report_sha1"] == digest and saved.get("judge_version", 1) >= 2:
            same_facts = [f["fact"] for f in saved["facts"]] == facts
            if saved["judge_version"] == JUDGE_VERSION and same_facts:
                return saved
            first_model = saved["judge_model"]
            old_rows = {c["claim"]: c for c in saved["claims"] if c["judged"]}   # aynı kararlar yeniden sorulmaz
            old_facts = {f["fact"]: f for f in saved["facts"] if f["covered"] is not None}

    ensure_indexed(meta)
    claims = split_claims(report)
    todo = [c for c in claims if c not in old_rows]
    print(f"  hakem ({model}): {len(claims)} iddia ({len(todo)} yeni), {len(facts)} referans bilgi", flush=True)
    first, pool = judge_claims(todo, meta["papers"]) if todo else ({}, [])
    rows = []
    for i, c in enumerate(claims, start=1):
        if c in old_rows:
            rows.append({**old_rows[c], "claim_id": i})
            continue
        v = first.get(todo.index(c) + 1)
        rows.append({
            "claim_id": i, "claim": c, "cited": citations(c),
            "invalid_citations": [x for x in citations(c) if x not in meta["papers"]],
            "judged": v is not None,
            "factual": v.factual if v else None,
            "cited_support": v.cited_support if v else None,
            "any_support": v.any_support if v else None,
            "reason": v.details if v else "",
            "evidence": [e for e in pool if e["id"] in (v.evidence_ids if v else [])],
        })
    again = recheck_claims({r["claim_id"]: r["claim"] for r in rows if not r.get("first_any_support") and
                            needs_recheck(r["claim"], r["factual"], r["any_support"], r["cited_support"])}, meta)
    for r in rows:
        if r["claim_id"] in again:
            v = again[r["claim_id"]]
            r.update(first_any_support=r["any_support"], first_cited_support=r["cited_support"],
                     any_support=v.any_support, cited_support=v.cited_support, reason=v.details)
        if r["judged"] and r["invalid_citations"]:   # listede olmayan makaleye atıf: her durumda yanlış
            r["cited_support"] = "no"

    new_facts = [f for f in facts if f not in old_facts]
    fv = judge_facts(new_facts, report) if new_facts else {}
    for i, f in enumerate(new_facts, start=1):
        old_facts[f] = {"covered": fv[i].covered if i in fv else None, "quote": fv[i].quote if i in fv else ""}
    saved = {"report": name, "report_sha1": digest, "topic": meta["topic"], "strategy": meta["strategy"],
             "judge_version": JUDGE_VERSION, "judge_model": first_model, "recheck_model": model, "n_reference_facts": len(facts),
             "claims": rows,
             "facts": [{"fact_id": i, "fact": f, "covered": old_facts[f]["covered"], "quote": old_facts[f]["quote"]}
                       for i, f in enumerate(facts, start=1)]}
    path.write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding="utf-8")
    return saved


# ---------------------------------------------------------------- 5. metrikler

def rate(num, den):
    return round(num / den, 3) if den else None


def metrics(j: dict, meta: dict) -> dict:
    judged = [c for c in j["claims"] if c["judged"]]
    factual = [c for c in judged if c["factual"]]
    cited = [c for c in factual if c["cited"]]
    facts = [f for f in j["facts"] if f["covered"] is not None]
    unjudged = len(j["claims"]) - len(judged)
    if unjudged:
        print(f"  ! hakem {unjudged} iddiaya cevap vermedi; bunlar hesaba katılmadı")
    return {
        "topic": meta["topic"], "strategy": meta["strategy"],
        "claims": len(judged), "factual_claims": len(factual),
        "supported": sum(c["any_support"] == "yes" for c in factual),
        "partial": sum(c["any_support"] == "partial" for c in factual),
        "unsupported": sum(c["any_support"] == "no" for c in factual),
        "hallucination_rate": rate(sum(c["any_support"] == "no" for c in factual), len(factual)),
        "hallucination_rate_strict": rate(sum(c["any_support"] != "yes" for c in factual), len(factual)),
        "cited_claims": len(cited),
        "uncited_factual_claims": len(factual) - len(cited),
        "invalid_citations": sum(bool(c["invalid_citations"]) for c in cited),
        "citation_accuracy": rate(sum(c["cited_support"] in ("yes", "partial") for c in cited), len(cited)),
        "citation_accuracy_strict": rate(sum(c["cited_support"] == "yes" for c in cited), len(cited)),
        "coverage": rate(sum({"yes": 1, "partial": 0.5, "no": 0}[f["covered"]] for f in facts), len(facts)),
        "coverage_strict": rate(sum(f["covered"] == "yes" for f in facts), len(facts)),
        "reference_facts": len(facts),
        "latency_s": meta.get("latency_s"),
        "llm_calls": meta.get("llm_calls"),
        "revisions": meta.get("revisions"),
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel Türkçe karakterleri doğru açsın
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def summarize(rows: list[dict]) -> list[dict]:
    keys = ["hallucination_rate", "hallucination_rate_strict", "citation_accuracy", "citation_accuracy_strict",
            "coverage", "coverage_strict", "latency_s", "llm_calls"]
    groups = defaultdict(list)
    for r in rows:
        groups[r["strategy"]].append(r)
    out = []
    for strategy, rs in groups.items():
        row = {"strategy": strategy, "runs": len(rs)}
        for k in keys:
            vals = [r[k] for r in rs if r[k] is not None]
            row[k] = round(sum(vals) / len(vals), 3) if vals else None
        out.append(row)
    order = ["basic", "role", "cot", "reflection", "single_agent_baseline"]
    return sorted(out, key=lambda r: order.index(r["strategy"]) if r["strategy"] in order else 99)


def sample_for_manual_check(judgments: list[dict], n: int) -> None:
    pool = [(j["report"], c) for j in judgments for c in j["claims"] if c["judged"] and c["factual"]]
    random.Random(42).shuffle(pool)  # sabit tohum: ikinizde de aynı örnekler çıkar
    rows = [{
        "report": rep, "claim_id": c["claim_id"], "claim": c["claim"],
        "judge_any_support": c["any_support"], "judge_cited_support": c["cited_support"],
        "judge_reason": c["reason"],
        "evidence": " || ".join(f"[{e['paper_id']} s.{e['page']}] {e['text'][:300]}" for e in c["evidence"]),
        "human_agrees (yes/no)": "", "note": "",
    } for rep, c in pool[:n]]
    write_csv(EVAL_DIR / "judge_check.csv", rows)
    print(f"\nElle kontrol formu: eval/judge_check.csv ({len(rows)} karar). "
          f"Her satırda PDF'e bakıp 'human_agrees' sütununa yes/no yazın.")


TOKENS = UsageMetadataCallbackHandler()   # harcamayı görebilmek için


def main():
    llm.get_llm(JUDGE_FAST).callbacks = [TOKENS]
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", help="sadece bu konunun raporları")
    ap.add_argument("--force", action="store_true", help="kayıtlı hakem kararlarını yok say, yeniden değerlendir")
    ap.add_argument("--sample", type=int, default=0, help="elle kontrol için kaç hakem kararı örneklensin")
    a = ap.parse_args()

    rows, judgments = [], []
    for md in sorted(OUTPUT_DIR.glob("*.md")):
        meta_path = md.with_suffix(".json")
        if not meta_path.exists():
            continue
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if a.topic and cache.slug(meta["topic"]) != cache.slug(a.topic):
            continue
        print(f"[Eval] {md.name}")
        try:
            j = judge(md.stem, md.read_text(encoding="utf-8"), meta, a.force)
        except Exception as e:
            print(f"  ! değerlendirilemedi: {str(e)[:200]}")
            if isinstance(e, llm.LLMUnavailable):
                print("  Kalan raporlar sonra değerlendirilir (kaydedilen kararlar tekrar istek atmaz).")
                break
            continue
        judgments.append(j)
        rows.append(metrics(j, meta))

    if not rows:
        print("Değerlendirilecek rapor yok. Önce main.py / baseline.py ile rapor üretin (outputs/).")
        return
    write_csv(RESULTS_DIR / "results.csv", rows)
    summary = summarize(rows)
    if TOKENS.usage_metadata:
        print("\nBu çalıştırmanın token kullanımı:", {m: (u["input_tokens"], u["output_tokens"])
                                                    for m, u in TOKENS.usage_metadata.items()}, "(girdi, çıktı)")
    write_csv(RESULTS_DIR / "summary.csv", summary)
    print("\nStrateji         n  halüsinasyon  atıf doğr.  kapsama  süre(s)")
    for s in summary:
        f = lambda v: "-" if v is None else f"{v:.2f}"  # noqa: E731
        print(f"{s['strategy']:<16}{s['runs']:>2}  {f(s['hallucination_rate']):>12}  {f(s['citation_accuracy']):>10}"
              f"  {f(s['coverage']):>7}  {f(s['latency_s']):>7}")
    print("\nAyrıntı: results/results.csv, results/summary.csv, hakem kararları: eval/judgments/")
    if a.sample:
        sample_for_manual_check(judgments, a.sample)


if __name__ == "__main__":
    main()
