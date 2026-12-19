# Teslim Planı (19 → 25 Aralık 2026)

> Bu dosya `docs/GOREVLER.md`'deki 10 günlük planı **kalan 6 güne** sıkıştırır.
> Görevlerin ayrıntılı açıklaması (ne, neden) hâlâ GOREVLER.md'de; bu dosya **ne zaman, kim, bitti mi** sorularını cevaplar.
> Her akşam bu dosyadaki kutuları güncelleyip push'layın.

**Son teslim:** 25 Aralık 2026, 23:59 (STIX). Geç teslim kabul edilmiyor → **hedefimiz 25 Aralık öğlen.**

---

## 1. Hoca ne istiyor? (teslim listesi)

| # | Teslim | Nerede | Sorumlu |
|---|---|---|---|
| 1 | Rapor (.docx, `Final_Project_Template.docx` şablonuyla): Title, Abstract, Introduction, Method, Conclusion, References | STIX | İkimiz |
| 2 | İlk sayfada: iki ismin + öğrenci numaraları, grup no, teslim eden kişi, tarih | Rapor | Nurevşan |
| 3 | 5–10 dk video → YouTube **Unlisted** (Private değil!), link rapora | YouTube | İkimiz |
| 4 | App linki: GitHub repo (public olmalı ya da hocanın erişimi olmalı) | Rapor | Ahsen |
| 5 | Teslimden önce YouTube linkini **gizli sekmede** açıp test et | — | Teslim eden |
| 6 | STIX'e **sadece bir kişi** yükler | STIX | _karar verin_ |

Not: Şablonda ayrı bir "Results" başlığı yok. Şablon, test ve sonuçları **Method** bölümünün içinde istiyor → Method'un sonuna `2.5 Evaluation and Results` alt başlığı açacağız.

---

## 2. Şu anki durum (19 Aralık)

| Parça | Durum |
|---|---|
| Kod: 3 agent, LangGraph akışı, 4 prompt stratejisi, baseline, cache | ✅ Yazıldı |
| arXiv, PDF, ChromaDB araçları | ✅ API anahtarsız test edildi |
| Gradio arayüzü, Colab notebook | ✅ Yazıldı, gerçek LLM ile denenmedi |
| **Gerçek LLM ile uçtan uca çalıştırma** | ❌ Hiç yapılmadı — **en büyük risk** |
| Değerlendirme kodu (`evaluate.py`: halüsinasyon, atıf doğruluğu, kapsama) | ❌ Yok |
| 3 konu, referans cevaplar, tablo doğruluğu kontrolü | ❌ Yok |
| Semantic Scholar | ❌ Yok → **kapsam dışı**, raporda "future work" (bkz. §5) |
| Rapor, video | ❌ Yok |

---

## 3. Günlük plan

Kural: **22 Aralık akşamı kod dondurulur.** Sonrasında sadece hata düzeltme; yeni özellik yok.

### Gün 1 — Cmt 19 Ara: Kurulum + ilk gerçek çalıştırma
- [ ] **İkimiz:** Bu planı okuyup onaylayın; teslim eden kişiye karar verin.
- [ ] **İkimiz:** Kendi Gemini API anahtarınızı alın (https://aistudio.google.com/apikey). Ücretsiz kotanın günlük sınırını AI Studio'da kontrol edin (düşük olabilir; deney sayısını buna göre ayarlayacağız).
- [ ] **Ahsen:** Nurevşan'ı GitHub repo'ya collaborator olarak ekle.
- [ ] **İkimiz:** `pip install -r requirements.txt`, `python smoke_test.py` geçsin.
- [ ] **Nurevşan:** 3 konuyu seç (kriterler GOREVLER.md N1). Son karar: ____ / ____ / ____
- [ ] **Ahsen:** 1. konuda `python main.py "<konu>" --papers 5 --strategy reflection` çalıştır; çıkan hataları düzelt.

### Gün 2 — Paz 20 Ara: Önbelleği doldur + değerlendirme kodu
- [ ] **Ahsen:** 3 konunun hepsinde bir kez çalıştır → `data/cache/` içinde makaleler, tablolar, özet kartları hazır olsun (sonraki tüm deneyler bunu kullanır, kota yemez).
- [ ] **Ahsen:** `data/cache/` klasörünü Nurevşan'la paylaş (Drive/zip; git'e girmiyor) → ikimiz de aynı makalelerle çalışalım.
- [ ] **Nurevşan:** Claude ile `evaluate.py` yaz: rapordan iddiaları çıkar → kaynakla karşılaştır (LLM-as-a-judge) → halüsinasyon oranı, atıf doğruluğu, kapsama, süre → `results/*.csv`.
- [ ] **Nurevşan:** Arama isabeti kontrolü (N4): her konu için ilgili makale / 5.

### Gün 3 — Pzt 21 Ara: Elle yapılan ölçümler (en çok zaman alan gün)
- [ ] **Nurevşan:** Konu 1 ve 2 için referans cevaplar (N3) → `eval/reference_<konu>.md`
- [ ] **Ahsen:** Konu 3 için referans cevap.
- [ ] **Ahsen:** Tablo çıkarma doğruluğu (A3): 3 konudan 5'er tablo, hücre hücre → `eval/table_accuracy.csv`
- [ ] **Ahsen:** Görülen tablo hatalarına göre vision prompt / dpi iyileştirmesi (A4) — sadece net bir hata varsa.

### Gün 4 — Sal 22 Ara: Tüm deneyler + kod dondurma
- [ ] **İkimiz:** 15 çalıştırma (3 konu × 4 strateji + baseline). Kota için bölüşün: Ahsen konu 1–2, Nurevşan konu 3.
- [ ] **Nurevşan:** `evaluate.py`'yi 15 raporun hepsinde çalıştır.
- [ ] **İkimiz:** Hakem LLM'in 20 kararını elle kontrol (10'ar tane) → hakem–insan uyumu %.
- [ ] **Nurevşan:** Critic'in 5–10 bulgusu: gerçek sorun mu, yanlış alarm mı? (N5)
- [ ] **Ahsen:** Gradio demosunu bir konuda baştan sona dene (videoda kullanılacak).
- [ ] 🔒 **Akşam: kod dondurma.** README'yi güncelle, push.

### Gün 5 — Çar 23 Ara: Rapor
- [ ] **Claude ile:** Sonuç tabloları + 2 grafik (strateji başına halüsinasyon / atıf doğruluğu; multi-agent vs baseline).
- [ ] **Ahsen:** Method (2.1 mimari + diyagram, 2.2 Vision pipeline, 2.3 araçlar) + 2.5'teki tablo doğruluğu ve hata analizi.
- [ ] **Nurevşan:** Introduction, 2.4 prompt stratejileri, 2.5 sonuç tabloları, Conclusion, References.
- [ ] **Akşam:** İkimiz birbirinin kısmını okusun.

### Gün 6 — Per 24 Ara: Video + Abstract
- [ ] **İkimiz:** Abstract (150–250 kelime, en son yazılır).
- [ ] **İkimiz:** Video çekimi (akış aşağıda), YouTube'a **Unlisted** yükle, linki rapora koy.
- [ ] **Ahsen:** Repo public mi / hoca açabiliyor mu kontrol et, linki rapora koy.
- [ ] Raporu şablona son kez dök, .docx olarak kaydet.

### Gün 7 — Cum 25 Ara: Teslim (tampon gün)
- [ ] Gizli sekmede YouTube ve GitHub linklerini aç.
- [ ] İlk sayfa kontrolü: isimler, numaralar, grup no, tarih.
- [ ] **Öğlene kadar** STIX'e yükle. Kalan zaman sadece acil durum için.

---

## 4. Video akışı (5–10 dk, hedef ~8 dk)

| Süre | Konu | Kim |
|---|---|---|
| 0:00–1:00 | Problem: neden literatür taraması zor, tablolar/şekiller neden kaçıyor | Nurevşan |
| 1:00–3:00 | Mimari: 3 agent, LangGraph akışı, Vision pipeline | Ahsen (Vision), Nurevşan (Search/Critic) |
| 3:00–6:00 | Canlı demo (Gradio): konu yaz → rapor çıksın, tablo okuma örneği göster | Ahsen |
| 6:00–8:00 | Sonuçlar: 4 strateji + baseline karşılaştırma, tablo doğruluğu | Nurevşan |
| 8:00–8:30 | Kısıtlar, gelecek çalışma, kapanış | İkimiz |

İpucu: Demo canlı çalışırken kota/ağ hatası olabilir → önceden çalışmış bir konuyu (cache'li) kullanın, ekran kaydını kesip birleştirin.

---

## 5. Kapsam kararları (proposal'a göre)

| Proposal'da | Karar | Raporda nasıl yazılır |
|---|---|---|
| Semantic Scholar API | Yapılmıyor | "arXiv ile başladık; Semantic Scholar (atıf sayısıyla sıralama) future work" — proposal zaten "baseline çalıştıktan sonra" diyordu |
| 3–5 konu | 3 konu | "3 topics × 5 papers" |
| 5–10 makale / konu | 5 makale | Kota sınırı nedeniyle |
| 4 strateji + tek-agent baseline | Aynen | — |
| Metrikler: atıf doğruluğu, tablo doğruluğu, halüsinasyon, süre | Aynen (+ kapsama) | — |

Gün 2 sonunda ilerleme yavaşsa **ilk kesilecekler:** konu sayısı 3 → 2, sonra tablo kontrolü 15 → 10.

---

## 6. Çalışma kuralları

- **Git:** Her oturumdan önce `git pull`, bitince commit + push. Aynı dosyayı aynı anda düzenlemeyin; dosya sahipliği:
  - Ahsen: `litagent/agents/vision_agent.py`, `litagent/tools/pdf_tool.py`, `app.py`
  - Nurevşan: `search_agent.py`, `critic_agent.py`, `rag_store.py`, `evaluate.py`
  - Ortak (değiştirmeden önce haber verin): `prompts.py`, `graph.py`, `schemas.py`
- `.env` (API anahtarı) asla git'e girmez.
- Deney sonuçları (`results/`, `eval/`) git'e girer; `data/` girmez (büyük).
- Her gün sonunda bu dosyadaki kutuları işaretleyin.

---

## 7. Riskler

| Risk | Önlem |
|---|---|
| Gemini ücretsiz kotası yetmez | İki ayrı anahtar; cache sayesinde makale/tablo okuma sadece bir kez; gerekirse konu/tablo sayısını düşür |
| İlk gerçek çalıştırmada çok hata çıkar | Gün 1'de hemen deniyoruz; 2 gün tampon var |
| Referans cevap yazmak uzun sürer | Makale başına sadece abstract + sonuç tablosu + conclusion (~30 dk) |
| Video günü kayıt/yükleme sorunu | 24'ünde yükle, 25'i tampon |

## 8. Açık sorular
- [ ] Grup numaramız? (Hocaya sor / STIX'e bak)
- [ ] STIX'e kim yükleyecek?
- [ ] Rapor dili: İngilizce (proposal İngilizce idi) — onay?
