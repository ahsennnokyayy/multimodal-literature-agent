"""API anahtarı GEREKTİRMEYEN test: arXiv arama, PDF indirme, tablo/şekil bulma, ChromaDB.
    python smoke_test.py
"""
from litagent.config import MAX_FIGURES_PER_PAPER, MAX_TABLES_PER_PAPER
from litagent.tools import pdf_tool, rag_store
from litagent.tools.arxiv_tool import download_pdf, search_arxiv

papers = search_arxiv('all:"retrieval augmented generation" AND all:evaluation', max_results=2)
print(f"arXiv: {len(papers)} makale bulundu")
for p in papers:
    download_pdf(p)
    pages = pdf_tool.extract_pages(p.pdf_path)
    caps = pdf_tool.find_captions(p.pdf_path)
    chunks = pdf_tool.chunk_pages(pages)
    rag_store.index_chunks(p.paper_id, chunks)
    print(f"\n[{p.paper_id}] {p.title}\n  {len(pages)} sayfa, {len(chunks)} parça, "
          f"{sum(c.kind == 'table' for c in caps)} tablo, {sum(c.kind == 'figure' for c in caps)} şekil")
    for c in pdf_tool.pick_visuals(caps, MAX_TABLES_PER_PAPER, MAX_FIGURES_PER_PAPER):
        print(f"  seçilen: {c.kind} {c.number} (s.{c.page}) {c.text[:70]}")
    t = [c for c in caps if c.kind == "table"]
    if t:
        md = pdf_tool.extract_tables_markdown(p.pdf_path, t[0].page)
        print(f"  PyMuPDF tablo bulucu s.{t[0].page}: {len(md)} tablo")
    assert pdf_tool.render_page_png(p.pdf_path, 1)[:4] == b"\x89PNG"

hits = rag_store.retrieve("how is retrieval quality evaluated", k=3)
print("\nRAG örnek sonuç:")
for h in hits:
    print(f"  [{h['paper_id']} s.{h['page']}] {h['text'][:100]}...")
print("\nSMOKE TEST OK")
