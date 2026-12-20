"""Vision & Document Agent: PDF metnini indeksler, tablo/şekilleri vision modeliyle okur,
her makale için yapılandırılmış özet (PaperExtraction) çıkarır."""
import time

from litagent import cache, llm, prompts
from litagent.config import MAX_VISUALS_PER_PAPER
from litagent.schemas import PaperExtraction, VisualElement, VisualReading
from litagent.tools import pdf_tool, rag_store


def read_visuals(paper) -> list[VisualElement]:
    key = f"visuals_{cache.slug(paper.paper_id)}"
    cached = cache.load(key)
    if cached is not None:
        return [VisualElement(**v) for v in cached]

    visuals, failed = [], 0
    captions = pdf_tool.pick_visuals(pdf_tool.find_captions(paper.pdf_path), MAX_VISUALS_PER_PAPER)
    for cap in captions:
        png = pdf_tool.render_page_png(paper.pdf_path, cap.page)
        hint = ""
        if cap.kind == "table":
            tables = pdf_tool.extract_tables_markdown(paper.pdf_path, cap.page)
            if tables:
                hint = "\n\nRule-based parser output for this page (may be wrong or incomplete):\n" + "\n\n".join(tables)[:3000]
        user = (f"Target element: {cap.kind} {cap.number}\nCaption: {cap.text}\n"
                f"Convert this {cap.kind} into structured text.{hint}")
        try:
            r: VisualReading = llm.structured_with_image(VisualReading, prompts.VISION_SYSTEM, user, png)
            content = r.content + (f"\n(Unclear values: {', '.join(r.unclear_values)})" if r.unclear_values else "")
        except Exception as e:
            print(f"[Vision] {paper.paper_id} {cap.kind} {cap.number} okunamadı: {str(e)[:200]}")
            if "RESOURCE_EXHAUSTED" in str(e):  # kota bitti: kalan tabloları denemenin anlamı yok
                raise
            failed += 1
            continue
        visuals.append(VisualElement(paper_id=paper.paper_id, kind=cap.kind, page=cap.page,
                                     caption=cap.text, content=content))
    if not failed:  # eksik okuma cache'lenmesin; yoksa sonraki çalıştırmalar eksik veriyle devam eder
        cache.save(key, [v.model_dump() for v in visuals])
    return visuals


def extract_paper(paper, visuals: list[VisualElement]) -> PaperExtraction:
    key = f"extraction_{cache.slug(paper.paper_id)}"
    cached = cache.load(key)
    if cached is not None:
        return PaperExtraction(**cached)

    hits = []
    for q in ("proposed method architecture", "datasets and experimental setup",
              "main results compared to baselines", "limitations and future work"):
        hits += rag_store.retrieve(q, paper_id=paper.paper_id, k=3)
    seen, uniq = set(), []
    for h in hits:
        if h["text"] not in seen:
            seen.add(h["text"])
            uniq.append(h)
    vis_txt = "\n\n".join(f"{v.kind.upper()} (p.{v.page}) {v.caption}\n{v.content}" for v in visuals)
    user = (f"paper_id: {paper.paper_id}\nTitle: {paper.title}\nAbstract: {paper.abstract}\n\n"
            f"Excerpts:\n{rag_store.format_hits(uniq)}\n\nParsed tables/figures:\n{vis_txt or 'none'}")
    ex: PaperExtraction = llm.structured(PaperExtraction, prompts.EXTRACT_SYSTEM, user)
    ex.paper_id, ex.title = paper.paper_id, paper.title
    cache.save(key, ex.model_dump())
    return ex


def document_node(state: dict) -> dict:
    t0 = time.time()
    all_visuals, extractions, papers = [], [], []
    for p in state["papers"]:
        try:
            pages = pdf_tool.extract_pages(p.pdf_path)
            rag_store.index_chunks(p.paper_id, pdf_tool.chunk_pages(pages))
            visuals = read_visuals(p)
            rag_store.index_chunks(p.paper_id, [(v.page, f"{v.caption}\n{v.content}") for v in visuals], kind="visual")
            extractions.append(extract_paper(p, visuals))
            all_visuals += visuals
            papers.append(p)
            print(f"[Vision] {p.paper_id}: {len(pages)} sayfa, {len(visuals)} tablo/şekil")
        except Exception as e:  # bozuk/taranmış PDF: işaretle ve devam et
            print(f"[Vision] {p.paper_id} işlenemedi, atlanıyor: {str(e)[:200]}")
            if "RESOURCE_EXHAUSTED" in str(e):
                raise RuntimeError("Günlük LLM kotası doldu; yarın veya başka bir anahtarla tekrar çalıştırın "
                                   "(şimdiye kadar okunanlar cache'te, tekrar harcanmaz).") from e
    return {"papers": papers, "visuals": all_visuals, "extractions": extractions,
            "timings": {"document": round(time.time() - t0, 1)}}
