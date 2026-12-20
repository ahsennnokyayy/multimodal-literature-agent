"""Değerlendirme (LLM-as-a-judge): outputs/ içindeki raporları ölçer.

    python evaluate.py                      # outputs/ içindeki tüm raporlar
    python evaluate.py --topic "retrieval augmented generation evaluation"
    python evaluate.py --sample 20          # + elle kontrol için 20 rastgele hakem kararı (B3)

Ölçülen metrikler (her rapor için):
  - Halüsinasyon oranı : hiçbir kaynakta dayanağı olmayan iddia / tüm olgusal iddialar
  - Atıf doğruluğu     : atıf yaptığı makale tarafından desteklenen iddia / atıflı olgusal iddialar
                         (listede olmayan paper_id'ye atıf otomatik olarak yanlış sayılır)
  - Kapsama            : raporda geçen referans bilgi / elle yazılmış referans cevaptaki tüm bilgiler
                         (eval/reference_<konu>.md varsa)
  - Süre, LLM çağrısı  : main.py / baseline.py'nin kaydettiği .json'dan

Nasıl çalışır:
  1. Rapor yerel olarak iddialara bölünür (cümleler, madde işaretleri, karşılaştırma tablosu satırları). Kota yemez.
  2. Her iddia için makalelerin ORİJİNAL PDF metninden (ChromaDB, kind="text") en yakın parçalar bulunur.
     Vision çıktısı kanıt olarak KULLANILMAZ: hakem sistemin kendi ara çıktısıyla değil, kaynakla karşılaştırmalı.
  3. Hakem LLM, rapor başına TEK istekte tüm iddiaları ve referans bilgileri puanlar.
     Hızlı model (LLM_FAST_MODEL) kullanılır; ana modelin kotasından yemez.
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
import random
import re
from collections import defaultdict
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from litagent import cache, llm
from litagent.config import OUTPUT_DIR, ROOT
from litagent.schemas import Paper
from litagent.tools import pdf_tool, rag_store
from litagent.tools.arxiv_tool import download_pdf

EVAL_DIR = ROOT / "eval"
JUDGE_DIR = EVAL_DIR / "judgments"
RESULTS_DIR = ROOT / "results"
for d in (JUDGE_DIR, RESULTS_DIR):
    d.mkdir(parents=True, exist_ok=True)

ID_RE = re.compile(r"\d{4}\.\d{4,5}")
EVIDENCE_PER_CITED_PAPER = 3   # atıf yapılan her makaleden kaç parça
EVIDENCE_FROM_ALL = 2          # (yanlış atıfı yakalamak için) tüm makalelerden kaç parça
EVIDENCE_CHARS = 1000

JUDGE_SYSTEM = """You are an impartial evaluation judge for an automated literature-review system.
You receive:
- CLAIMS: numbered statements taken from a generated review. Citations look like [paper_id].
- EVIDENCE: numbered excerpts from the ORIGINAL PDF text of the papers (ground truth). Table text may be
  garbled by PDF extraction (cells run together); read it carefully before deciding.
- REFERENCE FACTS (optional): facts a human wrote after reading the papers (may be in Turkish).

For EACH claim return:
- factual: false only if the claim states nothing checkable about the papers (pure structure, transition,
  generic opinion). Everything about methods, datasets, numbers, findings, comparisons is factual.
- cited_support: does the evidence from the paper(s) the claim CITES support it?
  "yes" = fully supported; "partial" = main point supported but a detail (e.g. a number) differs or is missing;
  "no" = not supported or contradicted; "n/a" = the claim cites no paper.
- any_support: does ANY evidence excerpt (any paper) support the claim? same scale: "yes" | "partial" | "no".
- evidence_ids: the evidence numbers you relied on (empty if none).
- reason: one short sentence.
Rules: numbers must match the evidence (rounding is fine). Do NOT use outside knowledge: if the evidence does
not show it, the answer is "no". A comparison across papers is supported only if both sides are supported.

For EACH reference fact return covered=true if the review states the same information (paraphrase is fine,
numbers must match), otherwise false."""


class ClaimVerdict(BaseModel):
    claim_id: int
    factual: bool
    cited_support: Literal["yes", "partial", "no", "n/a"]
    any_support: Literal["yes", "partial", "no"]
    evidence_ids: list[int] = Field(default_factory=list)
    reason: str = ""


class FactVerdict(BaseModel):
    fact_id: int
    covered: bool


class Judgment(BaseModel):
    claims: list[ClaimVerdict]
    facts: list[FactVerdict] = Field(default_factory=list)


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
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\[(])", line):    # cümlelere böl (ondalıklar bölünmez)
            if len(s.split()) >= 5:
                claims.append(s.strip())
    return claims


def citations(claim: str) -> list[str]:
    ids = []
    for group in re.findall(r"\[([^\]]+)\]", claim):
        ids += ID_RE.findall(group)
    return list(dict.fromkeys(ids))


# ---------------------------------------------------------------- 2. kanıt (orijinal PDF metni)

def ensure_indexed(meta: dict) -> None:
    """Başka bilgisayarda üretilmiş raporlar için: makalenin PDF metni ChromaDB'de yoksa indeksle (kota yemez)."""
    missing = [pid for pid in meta["papers"] if not rag_store.has_paper(pid)]
    if not missing:
        return
    papers = {}
    for f in glob.glob(str(cache.CACHE_DIR / f"search_{cache.slug(meta['topic'])}_*.json")):
        for p in json.loads(Path(f).read_text(encoding="utf-8"))["papers"]:
            papers[p["paper_id"]] = Paper(**p)
    for pid in missing:
        if pid not in papers:
            print(f"  ! {pid} için arama cache'i yok; bu makalenin kanıtı eksik kalacak")
            continue
        p = download_pdf(papers[pid])
        rag_store.index_chunks(pid, pdf_tool.chunk_pages(pdf_tool.extract_pages(p.pdf_path)))
        print(f"  {pid} PDF metni indekslendi")


def build_evidence(claims: list[str], paper_ids: list[str]):
    pool, key_to_id, per_claim = [], {}, []

    def add(hit):
        key = (hit["paper_id"], hit["text"][:200])
        if key not in key_to_id:
            key_to_id[key] = len(pool) + 1
            pool.append({"id": key_to_id[key], "paper_id": hit["paper_id"], "page": hit["page"],
                         "text": hit["text"][:EVIDENCE_CHARS]})
        return key_to_id[key]

    for c in claims:
        ids = []
        for pid in [x for x in citations(c) if x in paper_ids]:
            ids += [add(h) for h in rag_store.retrieve(c, paper_id=pid, k=EVIDENCE_PER_CITED_PAPER, kind="text")]
        k_all = EVIDENCE_FROM_ALL if citations(c) else EVIDENCE_PER_CITED_PAPER + 1
        ids += [add(h) for h in rag_store.retrieve(c, paper_ids=paper_ids, k=k_all, kind="text")]
        per_claim.append(sorted(set(ids)))
    return pool, per_claim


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


# ---------------------------------------------------------------- 3. hakem

def judge(name: str, report: str, meta: dict, force: bool) -> dict:
    digest = hashlib.sha1(report.encode("utf-8")).hexdigest()
    facts = load_reference_facts(meta["topic"])
    path = JUDGE_DIR / f"{name}.json"
    if path.exists() and not force:
        saved = json.loads(path.read_text(encoding="utf-8"))
        if saved["report_sha1"] == digest and saved["n_reference_facts"] == len(facts):
            return saved

    ensure_indexed(meta)
    claims = split_claims(report)
    pool, per_claim = build_evidence(claims, meta["papers"])
    ev_txt = "\n\n".join(f"E{e['id']} [{e['paper_id']} p.{e['page']}]: {e['text']}" for e in pool)
    cl_txt = "\n".join(f"C{i}: {c}\n   (evidence retrieved for this claim: "
                       f"{', '.join(f'E{x}' for x in per_claim[i - 1]) or 'none'})"
                       for i, c in enumerate(claims, start=1))
    fa_txt = "\n".join(f"F{i}: {f}" for i, f in enumerate(facts, start=1)) or "none"
    user = (f"Topic: {meta['topic']}\nPapers in this review: {', '.join(meta['papers'])}\n\n"
            f"CLAIMS:\n{cl_txt}\n\nEVIDENCE:\n{ev_txt}\n\nREFERENCE FACTS:\n{fa_txt}")
    print(f"  hakem: {len(claims)} iddia, {len(pool)} kanıt parçası, {len(facts)} referans bilgi")
    j: Judgment = llm.structured(Judgment, JUDGE_SYSTEM, user, fast=True)

    by_id = {v.claim_id: v for v in j.claims}
    rows = []
    for i, c in enumerate(claims, start=1):
        v = by_id.get(i)
        cited = citations(c)
        invalid = [x for x in cited if x not in meta["papers"]]
        rows.append({
            "claim_id": i, "claim": c, "cited": cited, "invalid_citations": invalid,
            "judged": v is not None,
            "factual": v.factual if v else None,
            # listede olmayan paper_id'ye atıf: hakem ne derse desin yanlış atıf
            "cited_support": ("no" if invalid else v.cited_support) if v else None,
            "any_support": v.any_support if v else None,
            "reason": v.reason if v else "",
            "evidence": [e for e in pool if e["id"] in (v.evidence_ids if v else [])],
        })
    covered = {f.fact_id: f.covered for f in j.facts}
    saved = {"report": name, "report_sha1": digest, "topic": meta["topic"], "strategy": meta["strategy"],
             "n_reference_facts": len(facts),
             "claims": rows,
             "facts": [{"fact_id": i, "fact": f, "covered": covered.get(i)} for i, f in enumerate(facts, start=1)]}
    path.write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding="utf-8")
    return saved


# ---------------------------------------------------------------- 4. metrikler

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
        "cited_claims": len(cited),
        "uncited_factual_claims": len(factual) - len(cited),
        "invalid_citations": sum(bool(c["invalid_citations"]) for c in cited),
        "citation_accuracy": rate(sum(c["cited_support"] in ("yes", "partial") for c in cited), len(cited)),
        "coverage": rate(sum(f["covered"] for f in facts), len(facts)),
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
    keys = ["hallucination_rate", "citation_accuracy", "coverage", "latency_s", "llm_calls"]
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


def main():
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
