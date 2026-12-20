# Ahsen — yapılacaklar listesi (20–25 Aralık)

Bitirdiğin maddenin başındaki `[ ]` işaretini `[x]` yap.
Genel plan için: [PLAN.md](PLAN.md). Görevlerin ayrıntısı için: [GOREVLER.md](GOREVLER.md).

## Bugün (20 Aralık) — kota harcamaz
- [ ] Nurevşan'a 3. konuyu ("Small language models for on-device inference") çalıştırmasını ve bitince `data/cache` klasörünü zip'leyip göndermesini söyle
- [ ] Kendi kod dosyalarını oku ve anla: `litagent/tools/pdf_tool.py`, `litagent/agents/vision_agent.py`
  (anlamadığın satırı Claude'a sor; hoca "bu kod ne yapıyor?" diye sorabilir)
- [ ] Tablo kontrolüne 1. konu ile başla:
  - `eval/table_check/retrieval_augmented_generation_evaluation.html` dosyasını tarayıcıda aç
  - Her kartta soldaki gerçek tabloyu sağdakiyle hücre hücre karşılaştır
  - `eval/table_accuracy.xlsx` içinde sarı hücreleri doldur: Toplam hücre, Doğru hücre, Not
  - Hedef: bu konudan en az 5 tablo

## 21 Aralık — 2. konu (kota ~11:00'de yenilenir)
- [ ] Claude'a "devam" yaz → "LLM hallucination detection" kaldığı yerden çalışsın (~12 istek)
- [ ] Çıkan raporu oku: `outputs/llm_hallucination_detection__reflection.md`
  (mantıklı mı, makalelerde olmayan bir şey yazmış mı?)
- [ ] Claude tablo kontrol dosyalarını 2. konu için de üretsin → bu konudan en az 5 tablo kontrol et
- [ ] Nurevşan'ın cache zip'i gelince Claude'a ver → 3. konu da tablo kontrolüne eklensin

## 22 Aralık — deneyler (kod dondurma günü)
- [ ] 1. ve 2. konuda kalan stratejileri çalıştır: basic, role, cot ve baseline
  (makaleler cache'te olduğu için her biri ~1–3 istek)
- [ ] 3. konunun stratejilerini Nurevşan çalıştırsın (ya da cache'i gelirse burada)
- [ ] Tablo kontrolünü bitir: toplam en az 15 tablo (her konudan 5)
- [ ] Nurevşan'ın `evaluate.py` sonuçlarından 10 tanesini elle kontrol et (halüsinasyon kararı doğru mu?)

## 23 Aralık — rapor
- [ ] Raporun **Method** bölümünü yaz: sistem mimarisi, 3 agent, araçlar, veri, test yöntemi
- [ ] **Sonuçlar**: tablo okuma doğruluğu (Excel'deki Özet sayfası) + strateji karşılaştırma tablosu
- [ ] Mimari diyagramı rapora ekle (Claude hazırlayabilir)

## 24 Aralık — video
- [ ] 5–10 dakikalık video: problem → sistem nasıl çalışıyor → canlı demo (`python app.py`) → sonuçlar
- [ ] YouTube'a **Unlisted** olarak yükle, linki rapora koy

## 25 Aralık — teslim (öğlene kadar)
- [ ] Rapor son okuma (Abstract en son yazılır)
- [ ] GitHub linki rapora eklendi mi kontrol et
- [ ] STIX'e yükle
- [ ] Proje bitince Gemini API anahtarını sil, yenisini al (anahtar sohbette paylaşıldı)
