"""Çalıştırma:
    python main.py "retrieval augmented generation evaluation" --papers 5 --strategy reflection
Strateji: basic | role | cot | reflection
"""
import argparse
import json
import time
from pathlib import Path

from litagent import cache, llm
from litagent.config import OUTPUT_DIR
from litagent.graph import build_graph


def run(topic: str, strategy: str, papers: int, out_dir: Path = OUTPUT_DIR) -> dict:
    llm.STATS["calls"] = llm.STATS["retries"] = 0
    t0 = time.time()
    final = build_graph().invoke(
        {"topic": topic, "strategy": strategy, "max_papers": papers, "revisions": 0, "timings": {}},
        {"recursion_limit": 30},
    )
    meta = {
        "topic": topic, "strategy": strategy,
        "papers": [p.paper_id for p in final["papers"]],
        "visuals": len(final.get("visuals", [])),
        "revisions": final.get("revisions", 0),
        "llm_calls": llm.STATS["calls"],
        "llm_retries": llm.STATS["retries"],
        "latency_s": round(time.time() - t0, 1),
        "timings": final.get("timings", {}),
    }
    name = f"{cache.slug(topic)}__{strategy}"
    (out_dir / f"{name}.md").write_text(final["report"], encoding="utf-8")
    (out_dir / f"{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"\nRapor: {out_dir.name}/{name}.md\n{json.dumps(meta, indent=2)}")
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--papers", type=int, default=5)
    ap.add_argument("--strategy", default="reflection", choices=["basic", "role", "cot", "reflection"])
    a = ap.parse_args()
    try:
        run(a.topic, a.strategy, a.papers)
    except llm.LLMUnavailable as e:
        raise SystemExit(f"\nÇalıştırma durduruldu: {e}\n"
                         f"Bu çalıştırmada Google'a giden istek: {llm.STATS['calls']} "
                         f"(tekrar denemeler: {llm.STATS['retries']})")
