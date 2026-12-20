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
    """'Table 2:' / 'Figure 3.' ile başlayan blokları bulur. Her numara için bir başlık alınır.

    Gerçek başlıklarda numaradan sonra genelde ':' veya '.' gelir ("Table 2: ...").
    "Table 1 lists ..." gibi metin içi cümleler sadece o numara için gerçek başlık bulunamazsa kullanılır.
    """
    found: dict[tuple[str, int], Caption] = {}
    strong: set[tuple[str, int]] = set()
    with pymupdf.open(pdf_path) as doc:
        for pno, page in enumerate(doc, start=1):
            for block in page.get_text("blocks"):
                text = block[4].strip().replace("\n", " ")
                m = CAPTION_RE.match(text)
                if not m:
                    continue
                kind = "table" if m.group(1).lower().startswith("tab") else "figure"
                key = (kind, int(m.group(2)))
                is_strong = bool(re.match(r"[:.]", text[m.end(2):].lstrip()))
                if key in strong or (key in found and not is_strong):
                    continue
                found[key] = Caption(kind, int(m.group(2)), pno, text[:400])
                if is_strong:
                    strong.add(key)
    return sorted(found.values(), key=lambda c: (c.page, c.kind, c.number))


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


# Başlıkta geçen kelimelere göre puan: sonuç tabloları öne, istatistik/örnek/prompt tabloları arkaya.
RESULT_WORDS = {  # 2 puan: başlık doğrudan bir ölçüm sonucu anlatıyor
    "result": 2, "accuracy": 2, "performance": 2, "auroc": 2, "auc": 2, "f1": 2, "score": 2,
    "precision": 2, "recall": 2, "error rate": 2, "win rate": 2, "latency": 2, "throughput": 2,
    # 1 puan: genelde sonuçla ilgili ama her zaman değil
    "comparison": 1, "compare": 1, "benchmark": 1, "evaluation": 1, "baseline": 1, "ablation": 1,
    "outperform": 1, "effectiveness": 1, "speed": 1,
}
OVERVIEW_WORDS = {"overview": 2, "architecture": 2, "framework": 2, "pipeline": 2, "workflow": 2,
                  "illustration": 1, "method": 1, "process": 1}
LOW_VALUE_WORDS = ("statistic", "dataset", "corpus", "corpora", "hyperparameter", "hyper-parameter", "prompt",
                   "template", "example", "notation", "related work", "configuration", "setting", "case study",
                   "annotation guideline", "license", "list of")


def _score(c: Caption, good: dict[str, int]) -> int:
    t = c.text.lower()
    return sum(p for w, p in good.items() if w in t) - sum(w in t for w in LOW_VALUE_WORDS)


def pick_visuals(captions: list[Caption], limit: int) -> list[Caption]:
    """En fazla `limit` görsel seçer: önce sonuç tabloları, sonra yöntemi anlatan bir şekil.

    Literatür taraması için en değerli bilgi "hangi yöntem ne kadar başarılı" olduğundan,
    başlığı sonuç/karşılaştırma anlatan tablolar, veri seti istatistiği veya prompt örneği
    tablolarının önüne alınır. Eşit puanda makaledeki sıra korunur.
    """
    tables = [c for c in captions if c.kind == "table"]
    figures = [c for c in captions if c.kind == "figure"]
    tables.sort(key=lambda c: -_score(c, RESULT_WORDS))          # sort kararlı: eşitlikte sıra korunur
    figures.sort(key=lambda c: -_score(c, OVERVIEW_WORDS))  # sonuçlar zaten tablolarda; şekilden yöntem şeması
    picked = tables[: max(1, limit - 1)] if figures else tables[:limit]
    picked += figures[: limit - len(picked)]
    picked += [c for c in tables if c not in picked][: limit - len(picked)]  # şekil yoksa boşluğu tablolar doldurur
    return sorted(picked, key=lambda c: (c.page, c.kind, c.number))
