KONU: Small language models for on-device inference

> NASIL DOLDURULUR (bu satırları silmene gerek yok, evaluate.py sadece "- " ile başlayan satırları okur)
> - Her satır TEK bir bilgi. Sayılar makaleden aynen alındı, tablo numarası parantez içinde.
> - Taslak, makalelerin PDF'inden yapay zekâ (Claude) desteğiyle yazıldı; sistemin ürettiği rapora (outputs/) bakılmadı.
> - PDF'ler: papers/small_language_models_for_on_device_inference/ (s. = PDF sayfası)

[2411.05046] PhoneLM: an Efficient and Capable Small Language Model Family through Principled Pre-training (2024)
Bakılacak yerler: Abstract (s.1), Table 2 (s.4), Table 5 ve Table 6 (s.8), Conclusions (s.9).
- Yöntem: Mimari araması ön eğitimden (pre-training) önce yapılıyor: hedef telefon donanımında en hızlı çalışan mimari bulunup model ondan sonra eğitiliyor.
- Yöntem 2: PhoneLM ailesi 0.5B ve 1.5B boyutlarında; temel, talimat (Instruct) ve Android komutlarını çağıran (Call) sürümleri var; kod, ağırlıklar ve veri açık.
- Veri seti: Yalnız açık veri setleriyle eğitildi (DCLM-baseline, StarCoderData, OpenWebMath, Dolma); 1.5B model için 1.5T token kullanıldı (Tablo 1, Tablo 3).
- Veri seti 2: Fonksiyon çağırma için GPT-4 ile üretilmiş 10k örnekli sentetik DroidCall veri setiyle ince ayar yapıldı.
- Metrikler: 7 standart testte doğruluk (HellaSwag, WinoGrande, PIQA, SciQ, BoolQ, ARC-Easy, ARC-Challenge), DroidCall'da Accuracy ve Soft Accuracy, telefonda saniyedeki token sayısı.
- Sonuç 1: PhoneLM-1.5B 7 testte ortalama 67.31 alıyor; açık veriyle eğitilen SmolLM 1.7B'yi (66.49) geçiyor, DCLM 1.4B'nin (68.33) biraz altında (Tablo 5).
- Sonuç 2: PhoneLM-0.5B ortalama 60.43 ile kendi boyut grubunda en yüksek; ikinci SmolLM 360M 60.17 (Tablo 5).
- Sonuç 3: PhoneLM-1.5B-Call, DroidCall'da 75.0 doğrulukla GPT-4o-mini'yi (71.0) geçiyor; ince ayarsız Instruct sürümü yalnız 17.5 (Tablo 6).
- Sonuç 4: PhoneLM-1.5B, Xiaomi 14 CPU'sunda saniyede 58 token üretiyor; StableLM 2 1.6B'den 1.2 kat, SmolLM 1.7B'den 1.6 kat hızlı.
- Sonuç 5: Xiaomi 14 NPU'sunda prefill hızı saniyede 654 token; Qwen 2.5 1.5B'de 602.
- Sonuç 6: Aynı boyuttaki modellerde mimari, çıkarım hızını doğruluktan (loss) çok daha fazla etkiliyor.
- Kısıtlar: Hız ölçümleri tek bir telefonda (Xiaomi 14, Snapdragon 8 Gen 3) yapıldı; makalede ayrı bir kısıtlar bölümü yok.

[2411.09944] SlimLM: An Efficient Small Language Model for On-Device Document Assistance (2024)
Bakılacak yerler: Abstract (s.1), Table 1 (s.3), Table 5 ve Conclusion (s.6), Table 6 (s.9). (Table 9-13 sadece prompt metni.)
- Yöntem: SlimLM, telefonda belge asistanlığı için sıfırdan eğitilen 125M-1B parametreli bir model ailesi; özetleme, soru önerme ve soru cevaplama yapıyor.
- Yöntem 2: Önce Samsung Galaxy S24'te model boyutu, bağlam uzunluğu ve süre arasındaki en iyi denge aranıyor, sonra modeller buna göre eğitiliyor.
- Veri seti: Ön eğitim SlimPajama-627B ile, ince ayar yaklaşık 83K belgeden oluşturulan DocAssist ile yapıldı; DocAssist etiketlerini ticari bir LLM üretti.
- Metrikler: BLEU, ROUGE, STS ve GEval; niyet tespiti için doğruluk; telefonda hız için ITPS, OTPS, TTFT ve toplam süre.
- Sonuç 1: SlimLM-125M (ortalama 0.4052), SmolLM-135M-Instruct'ı (0.3694) geçiyor (Tablo 5).
- Sonuç 2: SlimLM-270M (0.4497) ve SlimLM-350M (0.4541), SmolLM-360M-Instruct'ı (0.4202) geçiyor (Tablo 5).
- Sonuç 3: SlimLM-1B (0.5182), daha büyük olan Qwen2-1.5B-Instruct'a (0.5396) yaklaşıyor ama onu geçemiyor (Tablo 5).
- Sonuç 4: Boyut büyüdükçe telefonda hız sert düşüyor: kısa bir soruda SmolLM-135M toplam 1.42 saniye, Llama-3.1-8B 269.99 saniye sürüyor (Tablo 1).
- Sonuç 5: SlimLM modelleri yaklaşık 800 token bağlamı verimli biçimde işleyebiliyor.
- Sonuç 6: İnce ayardan sonra modeller kullanıcı niyetini neredeyse kusursuz tanıyor; Tablo 6'daki en düşük doğruluk %99.81.
- Kısıtlar: Hız testleri tek bir üst seviye telefonda (Samsung Galaxy S24) yapıldı ve belgeler en fazla 1,000 tokena kesildi; ticari LLM genel performansta hâlâ önde.

[2604.24636] Less Is More: Engineering Challenges of On-Device Small Language Model Integration in a Mobile Application (2026)
Bakılacak yerler: Abstract (s.2), Table 4 (s.10), Table 5 (s.16), Table 6 (s.19), Threats to Validity ve Conclusion (s.29).
- Yöntem: Palabrita adlı Android kelime oyununa cihaz üstü SLM eklenmesini anlatan bir vaka çalışması; 5 günlük geliştirmenin 204 commit'lik Git geçmişi inceleniyor.
- Veri seti: Hazır bir veri seti yok; kanıt olarak yaklaşık 90'ı doğrudan yapay zekâ ile ilgili olan 204 commit kullanılıyor.
- Yöntem 2: Yayına giren iki model Gemma 4 E2B (2.6B parametre) ve Qwen3 0.6B (Tablo 3).
- Metrikler: Pixel 7 Pro'da prefill hızı, decode hızı ve başlatma süresi; ayrıca hata türlerinin sıklığı ve önem derecesi.
- Sonuç 1: Beş hata türü bulundu: çıktı formatı ihlali, kural ihlali, bağlam kalitesinin bozulması, gecikme uyumsuzluğu ve model seçimi kararsızlığı (Tablo 5).
- Sonuç 2: Kural ihlalleri çok sık ve kritik, gecikme uyumsuzluğu ise sistematik ve kritik olarak derecelendirildi (Tablo 5).
- Sonuç 3: LLM'in görevi adım adım küçültüldü: ilk gün 7 alan üretirken sonunda yalnız kısa ipuçları yazıyor, kelimeler hazır listeden geliyor (Tablo 6).
- Sonuç 4: Pixel 7 Pro CPU'sunda Gemma 4 E2B saniyede yaklaşık 30, Qwen3 0.6B yaklaşık 35 token üretiyor; başlatma süreleri yaklaşık 10 ve 5 saniye (Tablo 4).
- Sonuç 5: İşe yarayan önlemler: çok katmanlı ayrıştırma (parsing), hatayı bildirerek yeniden deneme, oturum yenileme ve LLM başarısız olursa hazır cevaba dönme.
- Sonuç 6: Ana ders: en güvenilir cihaz üstü LLM özelliği, LLM'in en az iş yaptığı özelliktir; yazarlar bunu 8 tasarım önerisine dönüştürüyor.
- Kısıtlar: Tek geliştirici, tek proje ve tek cihaz (Pixel 7 Pro) üzerinde yapıldı; hata sıklıkları kontrollü deney değil, gözleme dayalı tahmin.

[2505.05619] LiteLMGuard: Seamless and Lightweight On-Device Guardrails for Small Language Models against Quantization Vulnerabilities (2025)
Bakılacak yerler: Abstract (s.1), Table 1 (s.5), Table 2 (s.8), Conclusion ve Limitations (s.9).
- Yöntem: LiteLMGuard, telefondaki SLM'e gelen soruyu modele ulaşmadan önce süzen bir güvenlik katmanı; soruyu cevaplanabilir / cevaplanamaz diye sınıflandırıyor.
- Yöntem 2: Çözmeye çalıştığı sorun, kuantize edilmiş SLM'lerin zararlı sorulara doğrudan cevap verebilmesi; yazarlar buna dayalı "Open Knowledge Attacks" adlı bir tehdit modeli tanımlıyor.
- Yöntem 3: Modelden bağımsız çalışıyor ve yedi farklı cihaz üstü SLM ile denendi.
- Veri seti: Sınıflandırıcı, GPT-4o ile oluşturulan Answerable-or-Not veri setiyle eğitildi; güvenlik testleri AdvBench ve Behaviors veri setlerinde yapıldı.
- Metrikler: Sınıflandırma doğruluğu ve F1, güvensiz cevap oranı (URR), göreli güvenlik etkisi (RSE), filtreleme doğruluğu (PFA) ve gecikme.
- Sonuç 1: Denenen 7 sınıflandırıcı içinde en iyisi ELECTRA: doğruluk 97.75, F1 97.80 (Tablo 1).
- Sonuç 2: Güvensiz cevapları ortalama en az %87 azaltıyor (RSE).
- Sonuç 3: Filtreleme doğruluğu %94; genel sıralamada ShieldGemma'nın ardından ikinci.
- Sonuç 4: Ortalama gecikme yaklaşık 135 ms; üç telefonda (OnePlus 12, Pixel 8, Samsung S21) ölçüldü (Tablo 2).
- Sonuç 5: Bunu yalnız 15M parametreli bir modelle yapıyor; karşılaştırılan sunucu tabanlı koruma modelleri 100 kattan fazla büyük.
- Kısıtlar: Performans Answerable-or-Not veri setiyle sınırlı; sürekli eğitim olmadığı için görülmemiş sorular yanlış süzülebilir ve cihazın sınıflandırıcıyı çalıştırabilmesi gerekiyor.

[2512.02716] Menta: A Small Language Model for On-Device Mental Health Prediction (2025)
Bakılacak yerler: Abstract (s.1), Table 1 (s.12), Discussion (s.17), Conclusion (s.20), Table 4 (s.29).
- Yöntem: Menta, sosyal medya metninden ruh sağlığı tahmini için LoRA ile ince ayarlanmış 4B parametreli bir SLM; altı sınıflandırma görevinde birlikte eğitiliyor.
- Yöntem 2: Dengesiz sınıflar için dengeli doğruluğu (BACC) hedefleyen bir kayıp fonksiyonu kullanılıyor.
- Veri seti: Dreaddit, DepSeverity ve SDCNL gibi uzman veya insan etiketli Reddit veri setleri; görevler stres, depresyon ve intihar riskini kapsıyor.
- Metrikler: Doğruluk (ACC) ve dengeli doğruluk (BACC); telefonda TTFT, ITPS, OTPS, toplam süre ve RAM.
- Sonuç 1: İnce ayarsız en iyi SLM'e göre altı görevde ortalama %15.2 iyileşme sağlıyor.
- Sonuç 2: İnce ayarlı SLM'ler içinde en yüksek ortalama doğruluk (0.637) ve en yüksek BACC (0.564) Menta'da.
- Sonuç 3: 13B'lik modellerle karşılaştırınca depresyonda (Görev 2) önde: 0.80'e karşı Mental-Alpaca 0.78; streste (Görev 1) ise Mental-Alpaca ile aynı: 0.82 (Tablo 1).
- Sonuç 4: İntiharla ilgili görevlerde (4-6) 13B'lik modellerin gerisinde; örneğin Görev 5'te 0.51, Mental-FLAN-T5'te 0.87 (Tablo 1).
- Sonuç 5: iPhone 15 Pro Max üzerinde yaklaşık 3GB RAM ile gerçek zamanlı çalışıyor; 13B'lik modellerden yaklaşık 3.25 kat küçük.
- Sonuç 6: Tek görev için eğitilen sürümler kendi görevinde güçlü olabiliyor ama genel Menta görevler arasında daha dengeli (Tablo 3).
- Kısıtlar: Klinik doğrulama henüz yapılmadı; çok modlu ve çok dilli genişletmeler gelecek çalışmaya bırakıldı.

MAKALELER ARASI KARŞILAŞTIRMA:
- 2411.05046 (PhoneLM) ve 2411.09944 (SlimLM) ikisi de küçük modelleri sıfırdan eğitiyor ve telefondaki hızı tasarımın parçası yapıyor; PhoneLM genel amaçlı, SlimLM belge asistanlığına özel.
- 2512.02716 (Menta), 2411.05046 (PhoneLM-Call) ve 2411.09944 (SlimLM) göreve özel ince ayarın küçük modelleri kendi görevinde belirgin biçimde güçlendirdiğini gösteriyor.
- 2604.24636 küçük modellerin gerçek uygulamada format ve kural hataları yaptığını, 2505.05619 ise güvenlik açığı taşıyabildiğini gösteriyor; ikisi de modelin çevresine ek koruma katmanı koyuyor.
- 2411.09944, 2604.24636, 2505.05619 ve 2512.02716 cihaz üstü çalışmanın ana gerekçesi olarak kullanıcı gizliliğini öne çıkarıyor.
- Hız sonuçları doğrudan karşılaştırılamıyor, çünkü her makale farklı telefon ve model kullanıyor (Xiaomi 14, Galaxy S24, Pixel 7 Pro, iPhone 15 Pro Max).
