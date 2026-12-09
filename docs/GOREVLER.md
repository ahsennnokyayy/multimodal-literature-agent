# Proje Görev Rehberi — Ahsen & Nurevşan

Bu dosya, agent konusunda hiç bilginiz olmadığını varsayarak yazıldı. Önce 1. bölümü ikiniz de okuyun
(15 dakika), sonra kendi görevlerinize geçin.

---

## 1. Önce temel kavramlar (ikiniz de okuyun)

| Kavram | Basitçe ne demek | Projemizde nerede |
|---|---|---|
| **LLM** | ChatGPT, Gemini, Claude gibi metin üreten yapay zekâ modeli | Gemini kullanacağız |
| **API anahtarı** | LLM'i kendi kodumuzdan kullanabilmek için şifre gibi bir anahtar | `.env` dosyasına (Colab'de "Secrets" bölümüne) yazılır |
| **Prompt** | LLM'e verdiğimiz talimat metni | `prompts.py` dosyasında hepsi var |
| **Agent** | Sadece cevap veren değil, bir görevi olan, araç kullanan ve karar veren LLM programı. Örneğin "arXiv'de ara, PDF indir" | Search, Vision, Critic & Synthesizer |
| **Tool (araç)** | Agent'ın kullandığı normal kod fonksiyonları. Örneğin arXiv'de arama, PDF okuma | `tools/` klasörü |
| **Multi-agent** | Her biri tek işe odaklanan birden fazla agent'ın işbirliği. Tek bir LLM'e her şeyi yaptırmaktan daha az hata yapar (projenin iddiası bu) | 3 agent |
| **LangGraph** | Agent'ları bir akış şemasına bağlayan kütüphane. "Önce bu, sonra şu, şu olursa geri dön" | `graph.py` |
| **State (durum)** | Agent'ların ortak not defteri. Her agent bir şey okur ve bir şey ekler | `graph.py` içindeki `State` |
| **Embedding** | Bir metni, anlamını temsil eden sayı listesine çevirmek. Benzer anlamlı metinlerin sayıları birbirine yakın olur | ChromaDB bunu otomatik yapar |
| **ChromaDB / vektör veritabanı** | Embedding'leri saklayan ve "bu soruya en yakın metin parçası hangisi?" sorusuna cevap veren veritabanı | `rag_store.py` |
| **RAG** | LLM'e cevap yazdırmadan önce ilgili kaynak parçaları bulup önüne koymak. Böylece uydurmak yerine kaynaktan yazar | Vision ve Critic agent'ları kullanıyor |
| **Vision / multimodal** | Resim de okuyabilen LLM | Tablo ve şekil sayfalarının resmini Gemini'ye okutuyoruz |
| **Halüsinasyon** | LLM'in kaynakta olmayan bir bilgiyi uydurması. Örneğin yanlış bir doğruluk yüzdesi yazması | Ölçeceğimiz ana metrik |
| **Reflection (yansıtma)** | LLM'in yazdığını başka bir LLM'in (Critic) kontrol edip düzelttirmesi | Critic ↔ Synthesizer döngüsü |
| **Baseline** | Karşılaştırma için "en basit yöntem". Bizde tek agent, tek prompt, resim yok | `baseline.py` |

### Sistemimiz adım adım ne yapıyor?
```
Kullanıcı: "RAG evaluation" konusunu yazar
  │
  ▼
[Search Agent]   LLM konuyu arXiv sorgusuna çevirir → arXiv'den 15 aday makale gelir
                 → LLM bunları alakaya göre sıralar → en iyi 5'inin PDF'i indirilir
  │
  ▼
[Vision & Document Agent]
                 PDF metni okunur → parçalara bölünür → ChromaDB'ye kaydedilir
                 "Table 2:", "Figure 3:" başlıkları bulunur → o sayfanın resmi Gemini'ye gösterilir
                 → tablo yazıya çevrilir → her makale için özet kartı çıkarılır
                   (yöntem, veri setleri, sonuç sayıları, kısıtlar)
  │
  ▼
[Synthesizer]    5 makalenin kartlarına bakıp karşılaştırmalı literatür taraması yazar
  │
  ▼ (sadece "reflection" stratejisinde)
[Critic]         Taslağı kaynaklarla karşılaştırır: uydurma sayı veya yanlış atıf var mı?
                 Varsa → Synthesizer'a geri gönderir (en fazla 2 tur)
  │
  ▼
Rapor: outputs/ klasöründe Markdown dosyası
```

### Projenin cevaplayacağı 2 araştırma sorusu
1. **Agent AI dersi için:** Multi-agent sistem, tek agent'lı basit sisteme (baseline) göre daha az halüsinasyon yapıp daha doğru atıf veriyor mu?
2. **Prompt Engineering dersi için:** 4 prompt stratejisinden (basic, role, chain-of-thought, reflection) hangisi en doğru ve en az halüsinasyonlu sonucu veriyor?

Bu iki soruyu cevaplamak için ölçüm yapmamız gerekiyor. Görevlerin çoğu bu yüzden var.

### Ölçeceğimiz metrikler (proposal'da söz verdiklerimiz)
| Metrik | Nasıl hesaplanır | Kim / nasıl |
|---|---|---|
| **Halüsinasyon oranı** | Kaynakta dayanağı olmayan iddia sayısı / toplam iddia sayısı | Otomatik (LLM hakem) + elle örnek kontrol |
| **Atıf doğruluğu** | Doğru makaleye yapılmış atıf / toplam atıf | Otomatik + elle örnek kontrol |
| **Tablo çıkarma doğruluğu** | Doğru okunan tablo hücresi / toplam hücre | Elle (Ahsen) |
| **Kapsama (accuracy)** | Raporda geçen referans bilgi sayısı / referans cevaptaki toplam bilgi | Referans cevaplara göre (Nurevşan hazırlar) |
| **Süre (latency)** | Saniye | Kod otomatik kaydediyor |

---

## 2. Genel takvim (10 gün)

| Gün | Ahsen | Nurevşan |
|---|---|---|
| 1 | Gemini anahtarı al, bu dosyayı oku, Colab'de ilk çalıştırma | Gemini anahtarı al, bu dosyayı oku, 3 konu seç |
| 2 | Kendi kodunu oku ve anla (A2) | Kendi kodunu oku ve anla (N2) |
| 3–4 | Tablo okuma testi (A3), iyileştirme (A4) | Referans cevaplar (N3), arama kalitesi kontrolü (N4) |
| 5 | Gradio arayüzü testi (A5) | Critic kontrolü (N5) |
| 6–7 | **Birlikte:** 15 deney çalıştırma, halüsinasyon değerlendirmesi (B2, B3) | (aynı) |
| 8–9 | Rapor: Method kısmı, tablo sonuçları | Rapor: Introduction, Conclusion, References |
| 10 | **Birlikte:** Abstract, video, STIX'e yükleme | (aynı) |

**Önemli ipucu:** İkiniz de **ayrı birer Gemini anahtarı** alın. Ücretsiz kotanın günlük ve dakikalık
sınırı var; iki anahtarla iki kat deney çalıştırabilirsiniz.

---

## 3. AHSEN'in görevleri (Vision & Document Agent tarafı)

Proposal'da senin kısmın: *Vision & Document Agent, PDF ve tablo/şekil çıkarma, vision pipeline.*

### A1 — API anahtarı ve ilk çalıştırma (Gün 1)
- **Ne:** https://aistudio.google.com/apikey adresinden anahtar al, Colab notebook'unu baştan sona bir kez çalıştır.
- **Neden:** Sistemin gerçekten çalıştığını görmeden hiçbir şey test edemeyiz. İlk çalıştırmada hata çıkarsa hata mesajını Claude'a gönder, birlikte düzeltelim.

### A2 — Kendi kodunu anla (Gün 2)
- **Ne:** `tools/pdf_tool.py` ve `agents/vision_agent.py` dosyalarını oku. Anlamadığın her satırı Claude'a sor.
  Şu soruları cevaplayabiliyor olmalısın:
  1. PDF'te tablo ve şekilleri nasıl buluyoruz? (Cevap: "Table 2:" gibi başlıkları arıyoruz.)
  2. Neden tabloyu doğrudan metinden değil de sayfa resminden okuyoruz? (Cevap: Metin okuyucu tablo düzenini bozuyor, şekillerdeki bilgiyi hiç göremiyor. Projenin "multimodal" olmasının sebebi bu.)
  3. Neden makale başına en fazla 4 tablo/şekil okuyoruz? (Cevap: Ücretsiz API kotası ve süre.)
  4. "Cache" ne işe yarıyor? (Cevap: Aynı tabloyu iki kez API'ye göndermemek için. Hem kota tasarrufu sağlıyor hem her deneyin aynı veriyle yapılmasını.)
- **Neden:** Hoca sunumda "bu kısmı nasıl yaptınız?" diye sana soracak. Raporun Method bölümünü de sen yazacaksın.

### A3 — Tablo okuma doğruluğu testi (Gün 3–4) ⭐ en önemli görevin
- **Ne:** Sistem çalıştıktan sonra Vision Agent'ın okuduğu tablolar `data/cache/visuals_*.json` dosyalarında olacak. Bir Excel/Google Sheets açıp şunu yap:
  1. Her konudan 5 tablo seç (toplam 15 tablo).
  2. Her tablo için PDF'teki gerçek tabloyla modelin yazdığı tabloyu hücre hücre karşılaştır.
  3. Tabloya şunları yaz: `makale_id | tablo_no | toplam_hücre | doğru_hücre | yanlış_hücre | not`
  4. Tablo çıkarma doğruluğu = toplam doğru hücre / toplam hücre.
- **Neden:** Proposal'da "table extraction accuracy" ölçeceğimizi söyledik. Bu sayı raporun Results kısmına girecek ve projenin "multimodal" iddiasının kanıtı olacak.

### A4 — İyileştirme ve başarısız PDF'ler (Gün 4)
- **Ne:** A3'te sık hata gördüysen (örneğin sayılar karışıyorsa) `prompts.py` içindeki `VISION_SYSTEM` prompt'unu ya da resim çözünürlüğünü (`dpi=150` → `200`) değiştirip tekrar dene. Okunamayan PDF'leri not et.
- **Neden:** Proposal'ın "Risks" kısmında "taranmış PDF'leri işaretleyeceğiz, tablo hatalarını elle kontrol edeceğiz" dedik. Raporda "şu hataları gördük, şöyle düzelttik" yazmak çok değerli; buna *hata analizi* (error analysis) denir.

### A5 — Arayüz (Gün 5)
- **Ne:** Gradio arayüzünü dene: konu yaz, çalıştır, rapor ekrana gelsin. Videoda göstereceğimiz demo budur.
- **Neden:** Proposal'da "live demo" sözü verdik. Video için en etkili görüntü bu olacak.

### A6 — Rapor (Gün 8–9)
- **Method** bölümü: mimari diyagram, Vision pipeline anlatımı, kullanılan araçlar (PyMuPDF, Gemini, ChromaDB, LangGraph).
- **Results** içinde tablo çıkarma doğruluğu ve hata analizi.

---

## 4. NUREVŞAN'ın görevleri (Search, RAG, Critic & Synthesizer tarafı)

Proposal'da senin kısmın: *Search Agent, Critic & Synthesizer Agent, ChromaDB ile RAG.*

### N1 — API anahtarı ve 3 konu seçimi (Gün 1)
- **Ne:** Kendi Gemini anahtarını al. Sistemi test edeceğimiz 3 araştırma konusunu seç.
- **Nasıl iyi konu seçilir:**
  - arXiv'de çok makalesi olan bir yapay zekâ / bilgisayar bilimi konusu olsun (arXiv'de tıp veya sosyal bilim az).
  - Makalelerde **sonuç tabloları** bulunsun (benchmark karşılaştırmaları). Vision kısmını test etmemiz için bu gerekli.
  - Dar bir konu olsun. "Yapay zekâ" olmaz; "RAG değerlendirme yöntemleri" olur.
  - Örnek konular: *RAG evaluation*, *LLM hallucination detection*, *vision transformers for medical image segmentation*, *small language models on-device*, *LLM-based code generation benchmarks*.
- **Neden:** Proposal'da "3–5 konu üzerinde test edeceğiz" dedik. Tüm deneyler bu konular üzerinde yapılacak.

### N2 — Kendi kodunu anla (Gün 2)
- **Ne:** `agents/search_agent.py`, `tools/rag_store.py` ve `agents/critic_agent.py` dosyalarını oku. Anlamadığını Claude'a sor.
  Şu soruları cevaplayabiliyor olmalısın:
  1. Search Agent arXiv sorgusunu nasıl oluşturuyor, makaleleri nasıl sıralıyor?
  2. ChromaDB'de "en alakalı parçayı bulmak" nasıl çalışıyor? (Embedding ve benzerlik.)
  3. Critic neyi kontrol ediyor, ne zaman taslağı geri gönderiyor? (Desteksiz iddia veya yanlış atıf varsa; en fazla 2 tur.)
  4. Kaynakçayı neden LLM'e yazdırmıyoruz? (Cevap: LLM uydurma makale adı yazabilir; gerçek arXiv bilgisinden üretiyoruz.)
- **Neden:** Sunumda bu kısımları sen anlatacaksın.

### N3 — Referans cevaplar (Gün 3–4) ⭐ en önemli görevin
"Elle yazılacak kısım" budur.

- **Ne:** Sistem ilk çalıştığında her konu için hangi 5 makalenin seçildiği belli olacak (`data/cache/search_*.json`). Bu makaleleri **sen okuyacaksın** ve her biri için kısa bir "doğru cevap kartı" yazacaksın. Makalenin tamamını okumana gerek yok: **özet (abstract) + sonuç tablosu + conclusion** yeterli, makale başına yaklaşık 30–40 dakika sürer.
- **Şablon** (her konu için bir dosya; örneğin `referans_konu1.md`):
  ```
  KONU: RAG evaluation

  [2309.15217] Ragas: Automated Evaluation of RAG
  - Yöntem: Referans cevap olmadan RAG sistemini LLM ile puanlayan bir çerçeve
  - Veri seti: WikiEval
  - Önemli sonuçlar (sayılarla): Faithfulness'ta insanlarla %95 uyum (Tablo 1)
  - Kısıtlar: ...

  [makale 2] ...

  MAKALELER ARASI KARŞILAŞTIRMA:
  - A ve B aynı veri setini kullanıyor; A %85, B %80 rapor ediyor
  - Çelişki: A "X yöntemi daha iyi" diyor, C tersini buluyor
  ```
- **Neden:** Sistemin yazdığı raporun **doğru olup olmadığını** ölçmek için elimizde "doğru cevap" olmalı. Yoksa "sistem iyi çalışıyor" diyemeyiz, sadece "bir şey yazdı" deriz. Proposal'da "her konu için elle referans cevap hazırlayacağız" dedik. Kapsama (accuracy) metriği bu dosyalarla hesaplanacak.
- **İş bölümü önerisi:** 15 makale fazla gelirse 2 konuyu sen, 1 konuyu Ahsen yapsın.

### N4 — Arama kalitesi kontrolü (Gün 4)
- **Ne:** Her konu için Search Agent'ın seçtiği 5 makaleye bak: kaç tanesi gerçekten konuyla ilgili? Bir tabloya not et (`konu | ilgili makale sayısı / 5`). İlgisiz makale çoksa `prompts.py` içindeki `SEARCH_SYSTEM` prompt'unu iyileştir.
- **Neden:** Kötü makale seçilirse sonraki her adım kötü olur. Raporda "Search Agent'ın isabet oranı %X" demek iyi bir sonuçtur.

### N5 — Critic kontrolü (Gün 5)
- **Ne:** "reflection" stratejisiyle çalıştırınca terminalde `[Critic] tur 1: approved=False, desteksiz=3...` gibi satırlar çıkacak. Critic'in bulduğu sorunlara bak: gerçekten sorun mu, yoksa Critic yanlış alarm mı veriyor? 5–10 örneği not et.
- **Neden:** Reflection döngüsü projenin en önemli "agent" özelliği. İşe yarayıp yaramadığını raporda örnekle göstermek gerekiyor.

### N6 — Rapor (Gün 8–9)
- **Introduction:** Problem, neden önemli, benzer araçlar (Elicit, PaperQA), amaçlarımız.
- **Conclusion:** Ne başardık, kısıtlar, gelecek çalışmalar.
- **References:** Kullandığımız kütüphaneler ve makaleler (APA veya IEEE).

---

## 5. İKİNİZİN BİRLİKTE yapacakları

### B1 — 4 prompt stratejisini anlamak (Gün 2, 30 dk)
`prompts.py` dosyasındaki 4 Synthesizer prompt'unu birlikte okuyun:
| Strateji | Ne yapıyor |
|---|---|
| `basic` | "Bu makalelerle literatür taraması yaz." Hiçbir kural yok |
| `role` | "Sen kıdemli bir hakemsin" + katı kurallar ("sadece verilen kaynaklardan yaz, her cümleye atıf yap") |
| `cot` (chain-of-thought) | Role + "yazmadan önce adım adım düşün: yöntemleri listele, grupla, karşılaştır" |
| `reflection` | Role + Critic kontrol edip düzelttiriyor |

Prompt Engineering dersinin ana konusu bu karşılaştırma.

### B2 — Deneyleri çalıştırmak (Gün 6–7)
- **Ne:** 3 konu × (4 strateji + 1 baseline) = **15 çalıştırma**. Kota yetsin diye bölüşün: örneğin Ahsen 1. ve 2. konu, Nurevşan 3. konu.
- **Neden:** Araştırma sorularımızın cevabı bu sonuçlardan çıkacak.

### B3 — Halüsinasyon değerlendirmesi (Gün 7)
- **Ne:** Claude bir değerlendirme kodu yazacak (henüz yazılmadı). Bu kod her rapordaki iddiaları tek tek çıkarıp kaynaklarla karşılaştırarak halüsinasyon oranı ve atıf doğruluğu hesaplayacak; buna *LLM-as-a-judge* denir. Sizin işiniz:
  - Hakem LLM'in kararlarından **rastgele 20 tanesini elle kontrol etmek**: hakem doğru mu karar vermiş? İkiniz 10'ar tane bakın.
  - Referans cevaplarla (N3) karşılaştırıp kapsama oranını kontrol etmek.
- **Neden:** Sadece LLM'in LLM'i puanlaması güvenilir sayılmaz. "Hakem kararlarının %90'ı insan kontrolüyle uyuştu" yazabilirsek sonuçlarımız ciddiye alınır.

### B4 — Abstract, video, teslim (Gün 10)
- Abstract en son yazılır (150–250 kelime).
- Video (5–10 dk): problem (1 dk) → mimari (2 dk) → canlı demo (3 dk) → sonuç tabloları (2 dk) → kapanış. İkiniz de kendi kısmınızı anlatın.
- Kod GitHub'a, rapor ve video STIX'e.

---

## 6. Claude ne yapacak?
- Colab notebook'unu ve Gradio arayüzünü hazırlamak
- İlk çalıştırmadaki hataları düzeltmek
- Değerlendirme kodunu (halüsinasyon, atıf doğruluğu, kapsama) yazmak
- Sonuçlardan tablo ve grafik üretmek
- Anlamadığınız her kod satırını açıklamak, raporu Word şablonuna dökmeye yardım etmek
