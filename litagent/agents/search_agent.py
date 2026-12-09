"""Search Agent: konu -> arXiv sorgusu -> aday makaleler -> sıralama -> PDF indirme."""
import time

from litagent import cache, llm, prompts
from litagent.schemas import Paper, RankedPapers, SearchPlan
from litagent.tools.arxiv_tool import download_pdf, search_arxiv


def search_node(state: dict) -> dict:
    t0 = time.time()
    topic, n = state["topic"], state.get("max_papers", 5)
    key = f"search_{cache.slug(topic)}_{n}"

    # Aynı konu için tüm prompt stratejileri AYNI makale setini kullansın (adil karşılaştırma).
    cached = cache.load(key)
    if cached:
        papers = [Paper(**p) for p in cached["papers"]]
        print(f"[Search] cache'den {len(papers)} makale (sorgu: {cached['query']})")
    else:
        plan = llm.structured(SearchPlan, prompts.SEARCH_SYSTEM, f"Research topic: {topic}")
        print(f"[Search] arXiv sorgusu: {plan.query}")
        candidates = search_arxiv(plan.query, max_results=n * 3)
        if len(candidates) < n:  # sorgu çok darsa düz konu metniyle tekrar dene
            candidates += [p for p in search_arxiv(topic, n * 3) if p.paper_id not in {c.paper_id for c in candidates}]
        listing = "\n".join(f"- {p.paper_id}: {p.title} ({p.year}). {p.abstract[:300]}" for p in candidates)
        ranked = llm.structured(RankedPapers, prompts.RANK_SYSTEM, f"Topic: {topic}\n\nCandidates:\n{listing}")
        by_id = {p.paper_id: p for p in candidates}
        order = [by_id[i] for i in ranked.paper_ids if i in by_id]
        order += [p for p in candidates if p not in order]
        papers = order[:n]
        cache.save(key, {"query": plan.query, "papers": [p.model_dump() for p in papers]})

    ok = []
    for p in papers:
        try:
            ok.append(download_pdf(p))
        except Exception as e:  # indirilemeyen makale işaretlenip atlanır
            print(f"[Search] PDF indirilemedi {p.paper_id}: {e}")
    for p in ok:
        print(f"  - [{p.paper_id}] {p.title}")
    return {"papers": ok, "timings": {"search": round(time.time() - t0, 1)}}
