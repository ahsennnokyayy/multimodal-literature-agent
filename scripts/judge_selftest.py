"""Hakemin güvenilirlik testi: hakem, bilerek bozduğumuz cümleleri yakalıyor mu?

    python scripts/judge_selftest.py        # varsayılan: hızlı (ucuz) model

Raporlardan atıflı ve ondalıklı sayı içeren cümleler alınır; her birinin üç hâli sorulur:
  orijinal | bir sayısı değiştirilmiş | atfı başka makaleye çevrilmiş
Kapsama için: başka konunun referans bilgileri (hiçbiri raporda olmamalı) ve raporun kendi cümleleri (hepsi olmalı).
Sonuç: results/judge_selftest_<model>.json
"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import evaluate as ev  # noqa: E402

rng = random.Random(7)
N_PER_TOPIC = 6


def main():
    metas = [(p, json.loads(p.with_suffix(".json").read_text())) for p in sorted(ev.OUTPUT_DIR.glob("*__role.md"))]
    tally = {k: [0, 0] for k in ("orijinal_destekli", "sayi_yakalandi", "atif_yakalandi",
                                 "alakasiz_bilgi_reddedildi", "raporun_kendi_cumlesi_bulundu")}
    kayit = []
    for idx, (path, meta) in enumerate(metas):
        report = path.read_text(encoding="utf-8")
        ev.ensure_indexed(meta)
        cand = [c for c in ev.split_claims(report)
                if len(ev.citations(c)) == 1 and " | " not in c and re.search(r"\d\.\d", re.sub(ev.ID_RE, "", c))]
        rng.shuffle(cand)
        items = []
        for c in cand[:N_PER_TOPIC]:
            pid = ev.citations(c)[0]
            body = c.replace(pid, "@@")
            old = rng.choice(re.findall(r"(?<![\w.])\d+\.\d+", body))
            new = f"{float(old) * rng.choice([0.83, 1.19]):.{len(old.split('.')[1])}f}"
            items += [("orijinal_destekli", c),
                      ("sayi_yakalandi", re.sub(rf"(?<![\w.]){re.escape(old)}(?!\d)", new, body, count=1).replace("@@", pid)),
                      ("atif_yakalandi", c.replace(pid, rng.choice([p for p in meta["papers"] if p != pid])))]
        rng.shuffle(items)
        verdicts, _ = ev.judge_claims([c for _, c in items], meta["papers"])
        verdicts.update(ev.recheck_claims(   # gerçek değerlendirmedeki gibi: şüpheliler geniş kanıtla yeniden
            {i: c for i, (_, c) in enumerate(items, start=1) if i in verdicts and ev.needs_recheck(
                c, verdicts[i].factual, verdicts[i].any_support, verdicts[i].cited_support)}, meta))
        for i, (kind, c) in enumerate(items, start=1):
            v = verdicts.get(i)
            if v is None:
                continue
            ok = {"orijinal_destekli": v.any_support == "yes", "sayi_yakalandi": v.any_support != "yes",
                  "atif_yakalandi": v.cited_support == "no"}[kind]
            tally[kind][0] += ok
            tally[kind][1] += 1
            kayit.append({"tur": kind, "dogru": ok, "cumle": c, "any": v.any_support, "cited": v.cited_support, "details": v.details})
        other = ev.load_reference_facts(metas[(idx + 1) % len(metas)][1]["topic"])
        facts = [("alakasiz_bilgi_reddedildi", f) for f in rng.sample(other, 8)]
        facts += [("raporun_kendi_cumlesi_bulundu", c) for c in cand[-6:]]
        rng.shuffle(facts)
        fv = ev.judge_facts([f for _, f in facts], report)
        for i, (kind, f) in enumerate(facts, start=1):
            if i in fv:
                ok = fv[i].covered == ("no" if kind.startswith("alakasiz") else "yes")
                tally[kind][0] += ok
                tally[kind][1] += 1
                kayit.append({"tur": kind, "dogru": ok, "cumle": f, "covered": fv[i].covered, "quote": fv[i].quote})
    model = ev.LLM_FAST_MODEL if ev.JUDGE_FAST else ev.LLM_MODEL
    for k, (a, b) in tally.items():
        print(f"{k:<32}{a}/{b}")
    out = ev.RESULTS_DIR / f"judge_selftest_{model.split(':')[-1]}.json"
    out.write_text(json.dumps({"judge_model": model, "sonuc": tally, "ayrinti": kayit}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Ayrıntı: {out.relative_to(ev.ROOT)}")


if __name__ == "__main__":
    main()
