"""Single-agent baseline: aynı makaleler, tek LLM çağrısı, vision yok, RAG yok, critic yok.
Önce main.py ile aynı konu çalıştırılmış olmalı (makale seti cache'den alınır).
    python baseline.py "retrieval augmented generation evaluation" --papers 5
"""
import argparse
import json
import time
from pathlib import Path

from litagent import cache, llm, prompts
from litagent.config import OUTPUT_DIR
from litagent.schemas import Paper
from litagent.tools import pdf_tool
from litagent.tools.arxiv_tool import download_pdf

CHARS_PER_PAPER = 6000  # tek prompt'a sığması için her makaleden ilk kısım


def run(topic: str, n: int, out_dir: Path = OUTPUT_DIR) -> dict:
    cached = cache.load(f"search_{cache.slug(topic)}_{n}")
    if not cached:
        raise SystemExit("Önce main.py ile bu konuyu çalıştırın (aynı makale seti kullanılmalı).")
    papers = [download_pdf(Paper(**p)) for p in cached["papers"]]
    llm.STATS["calls"] = 0
    t0 = time.time()
    body = "\n\n".join(
        f"=== [{p.paper_id}] {p.title} ({p.year}) ===\n"
        + " ".join(pdf_tool.extract_pages(p.pdf_path))[:CHARS_PER_PAPER]
        for p in papers)
    out = llm.chat(prompts.BASELINE_SYSTEM, f"Topic: {topic}\n\n{body}")
    refs = "\n".join(f"- [{p.paper_id}] {p.title} ({p.year}). arXiv:{p.paper_id}." for p in papers)
    report = f"# Literature Review: {topic}\n\n{out}\n\n## References\n{refs}\n"
    meta = {"topic": topic, "strategy": "single_agent_baseline", "papers": [p.paper_id for p in papers],
            "llm_calls": llm.STATS["calls"], "latency_s": round(time.time() - t0, 1)}
    name = f"{cache.slug(topic)}__baseline"
    (out_dir / f"{name}.md").write_text(report, encoding="utf-8")
    (out_dir / f"{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Rapor: {out_dir.name}/{name}.md\n{json.dumps(meta, indent=2)}")
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--papers", type=int, default=5)
    a = ap.parse_args()
    run(a.topic, a.papers)
