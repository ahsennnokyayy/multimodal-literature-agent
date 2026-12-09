"""arXiv arama ve PDF indirme aracı (Search Agent tarafından kullanılır)."""
import time

import arxiv
import requests

from litagent.config import PDF_DIR
from litagent.schemas import Paper


def search_arxiv(query: str, max_results: int = 10) -> list[Paper]:
    client = arxiv.Client(page_size=max_results, delay_seconds=3, num_retries=3)
    search = arxiv.Search(query=query, max_results=max_results,
                          sort_by=arxiv.SortCriterion.Relevance)
    papers = []
    for r in client.results(search):
        papers.append(Paper(
            paper_id=r.get_short_id().split("v")[0],
            title=r.title.strip(),
            authors=[a.name for a in r.authors],
            year=r.published.year if r.published else None,
            abstract=r.summary.strip().replace("\n", " "),
            pdf_url=r.pdf_url,
        ))
    return papers


def download_pdf(paper: Paper) -> Paper:
    """PDF'i data/pdfs altına indirir; daha önce indirildiyse tekrar indirmez (cache)."""
    path = PDF_DIR / f"{paper.paper_id.replace('/', '_')}.pdf"
    if not path.exists() or path.stat().st_size == 0:
        resp = requests.get(paper.pdf_url, timeout=60,
                            headers={"User-Agent": "litagent-student-project/0.1"})
        resp.raise_for_status()
        path.write_bytes(resp.content)
        time.sleep(1)  # arXiv'e nazik davran
    paper.pdf_path = str(path)
    return paper
