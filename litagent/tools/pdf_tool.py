"""PyMuPDF ile PDF ayrıştırma: sayfa metni, tablo/şekil başlıkları ve sayfa görüntüleri."""
import re
from dataclasses import dataclass

import pymupdf

from litagent.config import CHUNK_OVERLAP, CHUNK_SIZE

CAPTION_RE = re.compile(r"^\s*(Table|Tab\.|Figure|Fig\.)\s*(\d+)\s*[:.]?", re.IGNORECASE)


@dataclass
class Caption:
    kind: str      # "table" | "figure"
    number: int
    page: int      # 1'den başlar
    text: str


def extract_pages(pdf_path: str) -> list[str]:
    """Her sayfanın metnini döndürür (sort=True çok sütunlu düzeni okuma sırasına sokar)."""
    with pymupdf.open(pdf_path) as doc:
        return [page.get_text("text", sort=True) for page in doc]


def find_captions(pdf_path: str) -> list[Caption]:
    """'Table 2:' / 'Figure 3.' ile başlayan blokları bulur. Aynı numaranın ilk geçişi alınır."""
    seen, captions = set(), []
    with pymupdf.open(pdf_path) as doc:
        for pno, page in enumerate(doc, start=1):
            for block in page.get_text("blocks"):
                text = block[4].strip().replace("\n", " ")
                m = CAPTION_RE.match(text)
                if not m:
                    continue
                kind = "table" if m.group(1).lower().startswith("tab") else "figure"
                key = (kind, int(m.group(2)))
                if key in seen:
                    continue
                seen.add(key)
                captions.append(Caption(kind, int(m.group(2)), pno, text[:400]))
    return captions


def extract_tables_markdown(pdf_path: str, page_no: int) -> list[str]:
    """PyMuPDF'in kural tabanlı tablo bulucusu. Vision modeline ipucu / yedek olarak kullanılır."""
    with pymupdf.open(pdf_path) as doc:
        page = doc[page_no - 1]
        try:
            return [t.to_markdown() for t in page.find_tables().tables]
        except Exception:
            return []


def render_page_png(pdf_path: str, page_no: int, dpi: int = 150) -> bytes:
    with pymupdf.open(pdf_path) as doc:
        return doc[page_no - 1].get_pixmap(dpi=dpi).tobytes("png")


def chunk_pages(pages: list[str]) -> list[tuple[int, str]]:
    """(sayfa_no, parça) listesi. RAG indeksine girer."""
    chunks = []
    for pno, text in enumerate(pages, start=1):
        text = re.sub(r"\s+", " ", text).strip()
        start = 0
        while start < len(text):
            chunks.append((pno, text[start:start + CHUNK_SIZE]))
            start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


def pick_visuals(captions: list[Caption], limit: int) -> list[Caption]:
    """Önce tablolar (benchmark sonuçları), sonra şekiller (mimari) seçilir."""
    tables = [c for c in captions if c.kind == "table"]
    figures = [c for c in captions if c.kind == "figure"]
    picked = tables[: max(1, limit // 2 + 1)]
    picked += figures[: limit - len(picked)]
    return picked[:limit]
