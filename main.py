"""Çalıştırma:
    python main.py "retrieval augmented generation evaluation" --papers 5 --strategy reflection
Strateji: basic | role | cot | reflection
"""
import argparse
import json
import time

from litagent import cache, llm
from litagent.config import OUTPUT_DIR
from litagent.graph import build_graph


def run(topic: str, strategy: str, papers: int) -> dict:
    llm.STATS["calls"] = 0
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
        "latency_s": round(time.time() - t0, 1),
        "timings": final.get("timings", {}),
    }
    name = f"{cache.slug(topic)}__{strategy}"
    (OUTPUT_DIR / f"{name}.md").write_text(final["report"], encoding="utf-8")
    (OUTPUT_DIR / f"{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"\nRapor: outputs/{name}.md\n{json.dumps(meta, indent=2)}")
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("topic")
    ap.add_argument("--papers", type=int, default=5)
    ap.add_argument("--strategy", default="reflection", choices=["basic", "role", "cot", "reflection"])
    a = ap.parse_args()
    run(a.topic, a.strategy, a.papers)
