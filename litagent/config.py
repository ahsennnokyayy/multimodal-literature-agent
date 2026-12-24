import os
from pathlib import Path

import truststore
from dotenv import load_dotenv

# Python'un Windows sertifika deposunu kullanmasını sağlar (antivirüs/ağ HTTPS denetimi yapan
# bilgisayarlarda "CERTIFICATE_VERIFY_FAILED" hatasını çözer).
truststore.inject_into_ssl()

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

LLM_MODEL = os.getenv("LLM_MODEL", "google_genai:gemini-3.5-flash")
# Yan işler (ör. değerlendirme hakemi) için ayrı model: ücretsiz kota model başına ayrı sayılır.
LLM_FAST_MODEL = os.getenv("LLM_FAST_MODEL", "google_genai:gemini-3.5-flash-lite")
LLM_TIMEOUT = float(os.getenv("LLM_TIMEOUT", "180"))  # saniye; tek bir isteğin en uzun bekleme süresi

DATA_DIR = ROOT / "data"
PDF_DIR = DATA_DIR / "pdfs"
CACHE_DIR = DATA_DIR / "cache"
CHROMA_DIR = Path(os.getenv("CHROMA_DIR") or DATA_DIR / "chroma")  # Windows: yolda ü/ı gibi harf varsa ChromaDB dizini yazamaz; .env ile düz harfli klasör verin
OUTPUT_DIR = ROOT / "outputs"

for d in (PDF_DIR, CACHE_DIR, CHROMA_DIR, OUTPUT_DIR):
    d.mkdir(parents=True, exist_ok=True)

# Maliyet / hız sınırları
MAX_TABLES_PER_PAPER = None    # makale başına okunacak en fazla tablo; None = makaledeki tüm tablolar
MAX_FIGURES_PER_PAPER = 1      # makale başına okunacak şekil (yöntem şeması); sonuçlar zaten tablolarda
VISION_BATCH_SIZE = 5          # tek vision isteğinde okunacak en fazla tablo/şekil (çok büyük istekler bozuk cevap döner)
MAX_REVISIONS = 2              # Critic -> Synthesizer reflection döngüsü üst sınırı
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200
