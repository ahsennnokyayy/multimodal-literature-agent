"""Critic & Synthesizer Agent: karşılaştırmalı rapor yazar, (reflection stratejisinde) kendi
taslağını kaynaklara karşı denetleyip düzeltir."""
import json
import re
import time

from litagent import llm, prompts
from litagent.schemas import Critique
from litagent.tools import rag_store

VISUAL_CHARS = 8000  # rapora/Critic'e verilen tablo başına en fazla karakter (1500 iken uzun tabloların sonu kesiliyordu)


def _evidence(state: dict) -> str:
    papers = "\n".join(f"- [{p.paper_id}] {p.title} ({p.year})" for p in state["papers"])
    ex = json.dumps([e.model_dump() for e in state["extractions"]], ensure_ascii=False, indent=1)
    vis = "\n\n".join(f"[{v.paper_id}] {v.kind.upper()} p.{v.page}: {v.caption[:150]}\n{v.content[:VISUAL_CHARS]}"
                      for v in state.get("visuals", []))
    return (f"Topic: {state['topic']}\n\nAllowed paper_ids:\n{papers}\n\n"
            f"Paper extractions (JSON):\n{ex}\n\nParsed tables/figures:\n{vis or 'none'}")


def synthesize_node(state: dict) -> dict:
    t0 = time.time()
    system = prompts.STRATEGIES[state["strategy"]]
    user = _evidence(state)
    crit = state.get("critique")
    if crit is not None and not crit.approved:
        issues = "\n".join(f"- {x}" for x in crit.unsupported_claims + crit.wrong_citations + crit.missing_conflicts)
        user += prompts.REVISE_SUFFIX.format(draft=state["draft"], feedback=f"{issues}\n{crit.feedback}")
    out = llm.chat(system, user)
    out = re.sub(r"<analysis>.*?</analysis>", "", out, flags=re.DOTALL).strip()  # CoT gerekçesini rapordan çıkar
    n = state.get("revisions", 0)
    print(f"[Synthesizer] taslak {n + 1} yazıldı ({len(out)} karakter)")
    prev = state.get("timings", {}).get("synthesize", 0)
    return {"draft": out, "timings": {"synthesize": round(prev + time.time() - t0, 1)}}


def critic_node(state: dict) -> dict:
    t0 = time.time()
    hits = rag_store.retrieve(state["draft"][:2000], k=8)  # taslağa en yakın kaynak parçaları
    user = (_evidence(state) + f"\n\nAdditional source excerpts:\n{rag_store.format_hits(hits)}"
            f"\n\nDRAFT TO VERIFY:\n{state['draft']}")
    c: Critique = llm.structured(Critique, prompts.CRITIC_SYSTEM, user)
    n = state.get("revisions", 0) + 1
    print(f"[Critic] tur {n}: approved={c.approved}, desteksiz={len(c.unsupported_claims)}, "
          f"yanlış atıf={len(c.wrong_citations)}, eksik çelişki={len(c.missing_conflicts)}")
    prev = state.get("timings", {}).get("critic", 0)
    return {"critique": c, "revisions": n, "timings": {"critic": round(prev + time.time() - t0, 1)}}


def finalize_node(state: dict) -> dict:
    """Kaynakçayı LLM'e bırakmadan, gerçek arXiv metadatasından üretir (uydurma atıf olmasın)."""
    refs = "\n".join(
        f"- [{p.paper_id}] {', '.join(p.authors[:3])}{' et al.' if len(p.authors) > 3 else ''} "
        f"({p.year}). *{p.title}*. arXiv:{p.paper_id}."
        for p in state["papers"])
    report = f"# Literature Review: {state['topic']}\n\n{state['draft']}\n\n## References\n{refs}\n"
    return {"report": report}
