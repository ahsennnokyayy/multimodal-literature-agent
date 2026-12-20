"""Tablo kontrolü (A3) için yardımcı dosyalar üretir. Kota HARCAMAZ, sadece cache'i okur.

    python scripts/table_review.py

Her konu için:
  eval/table_check/<konu>.html  -> her tablo için solda PDF sayfası, sağda sistemin okuduğu tablo
Tüm konular için tek Excel:
  eval/table_accuracy.xlsx      -> her konu ayrı sayfada; siz "Toplam hücre" ve "Doğru hücre" girersiniz,
                                   doğruluk yüzdesi ve "Özet" sayfası otomatik hesaplanır.

Excel zaten varsa SİLİNMEZ: girdiğiniz sayılar korunur, sadece yeni konular/tablolar eklenir.
Yeni bir konu çalıştırıldıktan sonra script'i tekrar çalıştırmanız yeterli.
"""
import base64
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pymupdf  # noqa: E402
from openpyxl import Workbook, load_workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

from litagent import cache  # noqa: E402
from litagent.config import CACHE_DIR  # noqa: E402
from litagent.schemas import Paper  # noqa: E402
from litagent.tools.arxiv_tool import download_pdf  # noqa: E402

OUT_DIR = ROOT / "eval" / "table_check"
XLSX = ROOT / "eval" / "table_accuracy.xlsx"
HEADERS = ["No", "Makale ID", "Makale başlığı", "Tablo", "Sayfa", "Toplam hücre",
           "Doğru hücre", "Yanlış hücre", "Doğruluk", "Not"]
WIDTHS = [5, 13, 45, 10, 7, 13, 12, 12, 11, 40]
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")  # kullanıcının dolduracağı hücreler


def load_topics():
    """search_<konu>_<n>.json dosyalarından konu -> makaleler, makale -> tablolar."""
    topics = []
    for f in sorted(CACHE_DIR.glob("search_*.json")):
        m = re.match(r"search_(.+)_(\d+)$", f.stem)
        if not m:
            continue
        slug = m.group(1)
        papers = [Paper(**p) for p in json.loads(f.read_text(encoding="utf-8"))["papers"]]
        tables = []
        for p in papers:
            visuals = cache.load(f"visuals_{cache.slug(p.paper_id)}") or []
            for v in visuals:
                if v["kind"] == "table":
                    tables.append((p, v))
        topics.append({"slug": slug, "name": slug.replace("_", " "), "papers": papers, "tables": tables})
    return topics


def table_label(caption: str) -> str:
    m = re.match(r"\s*(Table|Tab\.)\s*(\d+)", caption, re.IGNORECASE)
    return f"Table {m.group(2)}" if m else caption[:12]


def md_to_html(text: str) -> str:
    """Sistemin yazdığı Markdown tabloyu basit bir HTML tabloya çevirir."""
    out, rows = [], []

    def cell(s):
        s = html.escape(s.strip())
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)

    def flush():
        if rows:
            body = "".join(
                "<tr>" + "".join(f"<{'th' if i == 0 else 'td'}>{cell(c)}</{'th' if i == 0 else 'td'}>"
                                 for c in r) + "</tr>" for i, r in enumerate(rows))
            out.append(f"<table>{body}</table>")
            rows.clear()

    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|"):
            parts = s.strip("|").split("|")
            if all(re.fullmatch(r"\s*:?-{2,}:?\s*", c) for c in parts):
                continue  # ayraç satırı
            rows.append(parts)
        else:
            flush()
            if s:
                out.append(f"<p>{cell(s)}</p>")
    flush()
    return "\n".join(out)


def page_image(pdf_path: str, page: int) -> str:
    with pymupdf.open(pdf_path) as doc:
        jpg = doc[page - 1].get_pixmap(dpi=120).tobytes("jpeg", jpg_quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(jpg).decode()


CSS = """
body{font-family:Segoe UI,Arial,sans-serif;margin:24px;background:#f6f7f9;color:#222}
h1{margin-bottom:4px} .muted{color:#666}
.legend{background:#fff;border:1px solid #ddd;border-radius:8px;padding:12px 16px;margin:16px 0}
.card{background:#fff;border:1px solid #ddd;border-radius:8px;margin:20px 0;padding:16px}
.card h2{font-size:17px;margin:0 0 4px} .grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:12px}
.grid img{width:100%;border:1px solid #ccc;cursor:zoom-in} .grid img.zoom{position:fixed;inset:2%;width:96%;height:96%;
object-fit:contain;background:#fff;z-index:9;cursor:zoom-out;box-shadow:0 0 0 100vmax rgba(0,0,0,.6)}
table{border-collapse:collapse;font-size:13px;margin:6px 0} td,th{border:1px solid #bbb;padding:3px 6px}
th{background:#eef} .label{font-size:12px;font-weight:600;color:#555;text-transform:uppercase;margin-bottom:4px}
.caption{font-style:italic;color:#444;font-size:13px}
"""


def write_html(topic, start_numbers):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pdfs = {p.paper_id: download_pdf(p).pdf_path for p in topic["papers"]}
    legend = "".join(f"<li><b>{p.paper_id}</b> — {html.escape(p.title)}</li>" for p in topic["papers"])
    cards = []
    for (p, v), no in zip(topic["tables"], start_numbers):
        cards.append(f"""
<div class="card" id="t{no}">
  <h2>No {no} · {table_label(v['caption'])} · sayfa {v['page']}</h2>
  <div class="muted">{p.paper_id} — {html.escape(p.title)}</div>
  <div class="caption">{html.escape(v['caption'][:300])}</div>
  <div class="grid">
    <div><div class="label">PDF'teki gerçek sayfa (büyütmek için tıklayın)</div>
      <img src="{page_image(pdfs[p.paper_id], v['page'])}" onclick="this.classList.toggle('zoom')"></div>
    <div><div class="label">Sistemin okuduğu</div>{md_to_html(v['content'])}</div>
  </div>
</div>""")
    page = f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8">
<title>Tablo kontrolü — {html.escape(topic['name'])}</title><style>{CSS}</style></head><body>
<h1>Tablo kontrolü</h1>
<div class="muted">Konu: <b>{html.escape(topic['name'])}</b> · {len(topic['tables'])} tablo ·
Excel'de <b>{html.escape(sheet_name(topic))}</b> sayfasındaki "No" sütunu bu sayfadaki numaralarla aynıdır.</div>
<div class="legend"><b>Bu konunun makaleleri</b><ul>{legend}</ul>
Nasıl kontrol edilir: Her tabloda soldaki gerçek tabloyla sağdakini hücre hücre karşılaştırın. Excel'e o tablonun
toplam hücre sayısını ve doğru okunan hücre sayısını yazın. En az 5 tablo kontrol edin.</div>
{''.join(cards) or '<p>Bu konuda henüz okunmuş tablo yok.</p>'}
</body></html>"""
    path = OUT_DIR / f"{topic['slug']}.html"
    path.write_text(page, encoding="utf-8")
    return path


def sheet_name(topic) -> str:
    return topic["name"][:31].strip()  # Excel sayfa adı en fazla 31 karakter


def fill_sheet(ws, topic):
    """Mevcut satırları korur; sadece sayfada olmayan tabloları ekler. Satır no'larını döndürür."""
    if ws.cell(1, 1).value is None:  # yeni sayfa: başlık satırı
        for i, (h, w) in enumerate(zip(HEADERS, WIDTHS), start=1):
            ws.cell(1, i, h).font = Font(bold=True)
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = "A2"
    existing = {(ws.cell(r, 2).value, ws.cell(r, 4).value, ws.cell(r, 5).value): ws.cell(r, 1).value
                for r in range(2, ws.max_row + 1) if ws.cell(r, 2).value}
    numbers = []
    for p, v in topic["tables"]:
        key = (p.paper_id, table_label(v["caption"]), v["page"])
        if key in existing:
            numbers.append(existing[key])
            continue
        r = ws.max_row + 1
        no = r - 1
        values = [no, p.paper_id, p.title, key[1], v["page"], None, None,
                  f'=IF(OR(F{r}="",G{r}=""),"",F{r}-G{r})',
                  f'=IF(OR(F{r}="",F{r}=0,G{r}=""),"",G{r}/F{r})', None]
        for col, val in enumerate(values, start=1):
            ws.cell(r, col, val)
        ws.cell(r, 9).number_format = "0.0%"
        for col in (6, 7, 10):
            ws.cell(r, col).fill = INPUT_FILL
        ws.cell(r, 3).alignment = Alignment(wrap_text=True, vertical="top")
        existing[key] = no
        numbers.append(no)
    return numbers


def write_summary(wb, topics):
    if "Özet" in wb.sheetnames:
        del wb["Özet"]
    ws = wb.create_sheet("Özet", 0)
    ws.append(["Konu", "Kontrol edilen tablo", "Toplam hücre", "Doğru hücre", "Doğruluk"])
    for c in ws[1]:
        c.font = Font(bold=True)
    for t in topics:
        s = sheet_name(t).replace("'", "''")
        r = ws.max_row + 1
        ws.append([t["name"], f"=COUNT('{s}'!F:F)", f"=SUM('{s}'!F:F)", f"=SUM('{s}'!G:G)",
                   f'=IF(C{r}=0,"",D{r}/C{r})'])
        ws.cell(r, 5).number_format = "0.0%"
    last = ws.max_row
    r = last + 1
    ws.append(["TOPLAM", f"=SUM(B2:B{last})", f"=SUM(C2:C{last})", f"=SUM(D2:D{last})",
               f'=IF(C{r}=0,"",D{r}/C{r})'])
    ws.cell(r, 5).number_format = "0.0%"
    for c in ws[r]:
        c.font = Font(bold=True)
    for col, w in zip("ABCDE", (45, 20, 14, 13, 11)):
        ws.column_dimensions[col].width = w
    ws.append([])
    ws.append(["Sarı hücreleri siz doldurursunuz: her tablonun Toplam hücre ve Doğru hücre sayısı. Gerisi otomatik."])


def main():
    topics = load_topics()
    if not topics:
        sys.exit("Cache'te hiç konu yok (data/cache/search_*.json).")
    XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb = load_workbook(XLSX) if XLSX.exists() else Workbook()
    if "Sheet" in wb.sheetnames and len(wb.sheetnames) == 1:
        wb["Sheet"].title = sheet_name(topics[0])
    for t in topics:
        ws = wb[sheet_name(t)] if sheet_name(t) in wb.sheetnames else wb.create_sheet(sheet_name(t))
        numbers = fill_sheet(ws, t)
        path = write_html(t, numbers)
        print(f"{t['name']}: {len(t['papers'])} makale, {len(t['tables'])} tablo -> {path.relative_to(ROOT)}")
    write_summary(wb, topics)
    wb.save(XLSX)
    print(f"Excel: {XLSX.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
