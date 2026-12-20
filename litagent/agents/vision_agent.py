"""Vision & Document Agent: PDF metnini indeksler, tablo/şekilleri vision modeliyle okur,
her makale için yapılandırılmış özet (PaperExtraction) çıkarır."""
import time

from litagent import cache, llm, prompts
from litagent.config import MAX_FIGURES_PER_PAPER, MAX_TABLES_PER_PAPER, VISION_BATCH_SIZE
from litagent.schemas import PaperExtraction, VisualElement, VisualReading, VisualReadings
from litagent.tools import pdf_tool, rag_store


def _table_hint(paper, cap) -> str:
    """PyMuPDF'in kural tabanlı tablo çıktısı: vision modeline ipucu (yanlış olabilir)."""
    if cap.kind != "table":
        return ""
    tables = pdf_tool.extract_tables_markdown(paper.pdf_path, cap.page)
    if not tables:
        return ""
    return "\nRule-based parser output for this page (may be wrong or incomplete):\n" + "\n\n".join(tables)[:2000]


def _with_unclear(r: VisualReading) -> str:
    return r.content + (f"\n(Unclear values: {', '.join(r.unclear_values)})" if r.unclear_values else "")


def _read_batch(paper, captions) -> dict[int, str]:
    """Tüm hedefleri TEK istekte okur. Sonuç: {hedef_sırası: içerik}."""
    pages = sorted({c.page for c in captions})
    image_no = {p: i for i, p in enumerate(pages, start=1)}
    targets = "\n\n".join(
        f"Target {i}: {c.kind} {c.number} — on Image {image_no[c.page]} (page {c.page})\n"
        f"Caption: {c.text}{_table_hint(paper, c)}"
        for i, c in enumerate(captions, start=1))
    user = (f"Paper: {paper.title}\nImages: {len(pages)} page images, in order "
            f"({', '.join(f'Image {image_no[p]} = page {p}' for p in pages)}).\n\n{targets}")
    pngs = [pdf_tool.render_page_png(paper.pdf_path, p) for p in pages]
    r: VisualReadings = llm.structured_with_images(VisualReadings, prompts.VISION_BATCH_SYSTEM, user, pngs)
    return {x.target: _with_unclear(x) for x in r.readings if 1 <= x.target <= len(captions)}


def _read_one(paper, cap) -> str:
    """Yedek yol: tek hedefi tek istekte okur (toplu okuma bozuk cevap dönerse)."""
    user = (f"Target element: {cap.kind} {cap.number}\nCaption: {cap.text}\n"
            f"Convert this {cap.kind} into structured text.{_table_hint(paper, cap)}")
    png = pdf_tool.render_page_png(paper.pdf_path, cap.page)
    return _with_unclear(llm.structured_with_image(VisualReading, prompts.VISION_SYSTEM, user, png))


def read_visuals(paper) -> list[VisualElement]:
    key = f"visuals_{cache.slug(paper.paper_id)}"
    cached = cache.load(key)
    if cached is not None:
        return [VisualElement(**v) for v in cached]

    captions = pdf_tool.pick_visuals(pdf_tool.find_captions(paper.pdf_path),
                                     MAX_TABLES_PER_PAPER, MAX_FIGURES_PER_PAPER)
    contents: dict[int, str] = {}
    # Hedefler VISION_BATCH_SIZE'lık gruplar hâlinde okunur: 13 tablolu bir makale = 3 istek.
    for start in range(0, len(captions), VISION_BATCH_SIZE):
        group = captions[start:start + VISION_BATCH_SIZE]
        try:
            contents.update({start + i: c for i, c in _read_batch(paper, group).items()})
        except Exception as e:
            if isinstance(e, llm.LLMUnavailable):  # kota bitti / model yoğun: tek tek denemek sadece kota harcar
                raise
            print(f"[Vision] {paper.paper_id} toplu okuma başarısız, tek tek okunacak: {str(e)[:200]}")
    missing = [i for i in range(1, len(captions) + 1) if i not in contents]
    if missing and contents:
        print(f"[Vision] {paper.paper_id}: {len(missing)} hedef toplu cevapta yok, tek tek okunuyor")
    for i in missing:  # yedek yol: sadece eksik kalanlar için ek istek
        cap = captions[i - 1]
        try:
            contents[i] = _read_one(paper, cap)
        except Exception as e:
            print(f"[Vision] {paper.paper_id} {cap.kind} {cap.number} okunamadı: {str(e)[:200]}")
            if isinstance(e, llm.LLMUnavailable):
                raise

    visuals = [VisualElement(paper_id=paper.paper_id, kind=c.kind, page=c.page, caption=c.text, content=contents[i])
               for i, c in enumerate(captions, start=1) if i in contents]
    if len(visuals) == len(captions):  # eksik okuma cache'lenmesin; yoksa sonraki çalıştırmalar eksik veriyle devam eder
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
        except llm.LLMUnavailable:  # kota bitti / model yoğun: sonraki makalelere geçmek de kota harcar, dur
            raise
        except Exception as e:  # bozuk/taranmış PDF: işaretle ve devam et
            print(f"[Vision] {p.paper_id} işlenemedi, atlanıyor: {str(e)[:200]}")
    return {"papers": papers, "visuals": all_visuals, "extractions": extractions,
            "timings": {"document": round(time.time() - t0, 1)}}
