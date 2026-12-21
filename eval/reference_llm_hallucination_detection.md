KONU: LLM hallucination detection

> NASIL DOLDURULUR (bu satırları silmene gerek yok, evaluate.py sadece "- " ile başlayan satırları okur)
> - Her satır TEK bir bilgi. Sayılar tablodan aynen alındı, tablo numarası parantez içinde.
> - PDF'ler: papers/llm_hallucination_detection/

[2606.06959] OpenHalDet: A Unified Benchmark for Hallucination Detection across Diverse Generation Scenarios (2026)
Bakılacak yerler: Abstract, Table 1 (s.3), Table 2 (s.7), Bölüm 4.2 (s.8), Conclusion (s.9-10), Table 10 (s.34), Limitations (s.36).
- Yöntem: OpenHalDet, halüsinasyon dedektörlerini aynı prompt, cevap üretimi, etiketleme, puanlama ve metrik hesaplama adımlarıyla karşılaştıran birleşik bir benchmark ve açık kaynak kod tabanı.
- Yöntem 2: 16 dedektör erişim türüne göre üç gruba ayrılıyor: black-box (yalnız üretilen metin), gray-box (token olasılıkları) ve white-box (gizli katmanlar gibi iç model sinyalleri).
- Veri seti: 17 veri seti; soru-cevap, RAG, özetleme, matematik, bilimsel akıl yürütme, kod üretimi, ajan (araç kullanımı) ve çok dilli senaryoları kapsıyor (Tablo 1).
- Veri seti 2: Ana deneyler 4 modelde (Llama-3.1-8B, Llama-3.2-3B, Qwen3-8B, Qwen3-14B), ek deneyler Llama-3.3-70B'de yapıldı; cevaplar GPT-4o-mini ile doğru / halüsinasyon / cevaptan kaçınma olarak etiketlendi.
- Metrikler: Ana metrik AUROC; ek olarak maliyet için Cost@N (N örnek için geçen süre).
- Sonuç 1: Hiçbir dedektör ailesi her yerde en iyi değil: Llama-3.2-3B'de genel ortalamalar gray-box 66.47, black-box 66.07, white-box 65.91 (Tablo 2).
- Sonuç 2: Daha fazla model erişimi daha iyi tespit garantisi vermiyor: Qwen3-8B'de gray-box 64.61, white-box 64.97 ile neredeyse eşit; white-box içinde MIND 75.45, CCS ise 56.67 (Llama-3.2-3B).
- Sonuç 3: Black-box içinde modelin kendi söylediği güven (verbalized confidence, 57.99) birden çok cevabı karşılaştıran yöntemlerden (SelfCheckGPT-BERTScore 69.25, SelfCheckGPT-NLI 67.86, lexical similarity 69.16) daha zayıf (Llama-3.2-3B).
- Sonuç 4: Benzer AUROC'a sahip dedektörlerin maliyeti çok farklı olabiliyor; birden çok cevap üreten yöntemler en pahalısı, bu yüzden yalnız doğruluğa bakmak eksik.
- Sonuç 5: Llama-3.3-70B'de TriviaQA'da en yüksek AUROC white-box SAPLMA'nın (87.08); ama aile ortalamalarında white-box (72.83) black-box (75.46) ve gray-box (77.24) ortalamalarının altında (Tablo 10).
- Sonuç 6: Aynı 70B modelde SQuAD'da ise white-box aile ortalaması (70.49) black-box (63.76) ve gray-box (64.91) ortalamalarından yüksek (Tablo 10).
- Kısıtlar: Bazı dedektörler orijinal makalelerinden farklı, benchmark'a uyarlanmış sürümlerle çalıştırıldı; kapalı API modelleri, çok uzun bağlam ve çok modlu üretim kapsanmıyor; maliyet sonuçları donanıma bağlı.

[2603.22812] Efficient Hallucination Detection: Adaptive Bayesian Estimation of Semantic Entropy with Guided Semantic Exploration (2026)
Bakılacak yerler: Abstract, Table 1 (s.6), Table 2 ve Table 3 (s.7), Conclusion.
- Yöntem: Semantic entropy'yi sabit sayıda örnek yerine uyarlamalı (adaptive) Bayesçi bir yöntemle tahmin ediyor; tahminin varyansı bir eşiğin altına inince yeni cevap üretmeyi durduruyor.
- Yöntem 2: Anlam açısından kritik tokenları değiştirerek farklı anlamlı cevaplar keşfeden yönlendirilmiş keşif (guided semantic exploration) ve importance sampling kullanıyor.
- Veri seti: 4 serbest cevaplı soru-cevap veri seti (CoQA, TriviaQA, TruthfulQA, SimpleQA) ve 3 model (Llama-2-7B, Llama-3.1-8B, Mistral-Small-24B); cevapların doğruluğu GPT-4.1 ile değerlendirildi.
- Metrikler: AUROC; karşılaştırılan yöntemler P(True), SAR, Semantic Entropy (SE) ve SE_SDLG.
- Sonuç 1: Yöntem 24 ayarın 23'ünde en yüksek AUROC'u aldı; en güçlü rakip SE_SDLG'ye göre en fazla %16.9 iyileşme sağladı (TriviaQA, Mistral-Small-24B, N=2) (Tablo 1).
- Sonuç 2: Az örnekte avantaj daha büyük: ortalama iyileşme N=2'de %12.6, N=5'te %6.3; aynı performansa yaklaşık %50 daha az örnekle ulaşıyor.
- Sonuç 3: Örnek değer: Llama-2-7B, TriviaQA, N=5'te AUROC 0.897, SE_SDLG 0.827 (Tablo 1).
- Sonuç 4: Ablasyon (TriviaQA, Llama-3.1-8B): tam model 0.855 (N=2); Bayesçi çerçevesiz sabit örneklemeye geçince 0.759'a, yönlendirilmiş keşif kaldırılınca 0.823'e düşüyor (Tablo 2).
- Sonuç 5: Halüsinasyon oranları veri setine göre çok değişiyor: SimpleQA'da Llama-2-7B için %98.5, CoQA'da Mistral-Small-24B için %13.7 (Tablo 3).
- Kısıtlar: Yalnız kısa soru-cevap görevlerinde denendi; token olasılıklarına erişim gerektiriyor; çok modlu ve daha geniş belirsizlik görevleri gelecek çalışmaya bırakıldı.

[2607.10476] Hallucination Detection in Large Language Models using Diversion Decoding (2025)
Bakılacak yerler: Abstract, Table 3 ve Table 4 (s.11), Bölüm 5.3 (s.12-13), Conclusion (s.16).
- Yöntem: Diversion decoding: model önce greedy cevap veriyor, sonra aynı soruda ilk cevaba benzeyen tokenlar reddedilerek farklı bir cevap üretmeye zorlanıyor; modelin ilk cevabından vazgeçmeye direnci güven ölçüsü olarak kullanılıyor.
- Yöntem 2: Bu süreçten 6 özellik çıkarılıyor (reddedilen token sayısı, olasılık değerleri vb.) ve bir gradient boosting modeli cevabın halüsinasyon olup olmadığını tahmin etmeye eğitiliyor.
- Veri seti: TriviaQA'dan 4,900 soru (1,300 eğitim, 3,600 test); modeller 4-bit Llama 2 7B ve 13B.
- Metrikler: AUROC ve hesaplama maliyeti için genişleme oranı (expansion ratio: üretilen toplam token / ilk cevap tokenı).
- Sonuç 1: Diversion decoding Llama 7B'de 74.66% AUROC ile en iyi; en yakın rakip semantic entropy 71.9% (Tablo 3).
- Sonuç 2: Llama 13B'de diversion decoding 78.49%, semantic entropy 72.1% (Tablo 3).
- Sonuç 3: Diversion decoding'in genişleme oranı 3.6; 10 örnek kullanan lexical similarity ve semantic entropy'de bu oran 10 (Tablo 4).
- Sonuç 4: Eğitim verisi oranı %90'a çıkınca AUROC Llama 7B'de yaklaşık %82'ye ulaşıyor.
- Sonuç 5: Yöntem deterministik ve dış bilgi kaynağı gerektirmiyor; yaklaşık 2 cevap üretiyor, rakipler yaklaşık 10.
- Kısıtlar: Yalnız kısa cevaplı olgusal sorularda denendi, token olasılıklarına erişim gerektirdiği için açık kaynak modellerle sınırlı ve etiketli eğitim verisi gerekiyor.

[2407.04121] Hallucination Detection: Robustly Discerning Reliable Answers in Large Language Models (2023)
Bakılacak yerler: Abstract, Table 6 (s.6), Table 7 (s.8), Conclusion.
- Yöntem: RelD, bir LLM cevabının güvenilir olup olmadığını sınıflandıran ayrıştırıcı (discriminator) bir model; omurga olarak ELECTRA kullanıyor (BERT, RoBERTa ve DeBERTa'dan daha iyi çıktı).
- Veri seti: RelQA: 9 soru-cevap veri setinden (SQuAD, DuReader, HotpotQA, MSMARCO, NewsQA, QuAC, CoQA, TriviaQA-Web, TriviaQA-Wikipedia) oluşan, İngilizce-Çince iki dilli veri seti; 274,426 örnek.
- Veri seti 2: Cevaplar 5 LLM ile üretildi (LLaMA, BLOOM, GPT-J, GPT-3, GPT-3.5); toplam 1,372,130 örneğin 743,910'u güvenilir, 628,220'si güvenilmez etiketli.
- Metrikler: Cevaplar dört tür metrikle etiketlendi (LLM değerlendirmesi, insan, makine ve bileşik metrikler); RelD otomatik değerlendirmede doğruluk (ACC), insan değerlendirmesinde AUC ile ölçüldü.
- Sonuç 1: RelD tüm LLM'lerde otomatik ve insan değerlendirmesinde 0.8'in üzerinde; ortalama skor LLaMA 0.841, GPT-3.5 0.888 (Tablo 6).
- Sonuç 2: Otomatik ve insan değerlendirmeleri güçlü biçimde ilişkili (p<0.01); bu da otomatik etiketlemenin insan etiketlemesinin büyük ölçüde yerini alabileceğini gösteriyor.
- Sonuç 3: Dağılım dışı (OOD) veri setlerinde de çalışıyor: eğitim için 5 veya daha fazla veri seti kullanıldığında hem IID hem OOD'de 0.7'nin üzerinde (Tablo 7).
- Sonuç 4: Az veriyle genelleme zayıflıyor: LLaMA için 1'e 8 oranında insan değerlendirmesi OOD skoru 0.487 (Tablo 7).
- Kısıtlar: Yalnız soru-cevap ve diyalog formatında; eğitim için büyük, etiketli bir veri seti gerekiyor ve 2023 dönemi LLM'leriyle denendi.

[2512.22416] Hallucination Detection and Evaluation of Large Language Model (2025)
Bakılacak yerler: Abstract, Table 1 ve Table 2 (s.7), Table 3 (s.10), Limitation (s.13).
- Yöntem: Çok aşamalı KnowHalu doğrulama hattındaki LLM tabanlı yargıç yerine hafif bir sınıflandırma modeli olan HHEM (Hughes Hallucination Evaluation Model) kullanılıyor; sorular alt sorulara bölünüp bilgi getiriliyor.
- Veri seti: HaluEval soru-cevap ve özetleme veri setleri (test seti 10,000'den 1,000 örneğe indirildi); temel model Starling-LM-7B-alpha, özetleme karşılaştırmasında 11 farklı LLM.
- Metrikler: True Positive Rate (TPR), True Negative Rate (TNR), doğruluk ve süre.
- Sonuç 1: Soru-cevapta HHEM değerlendirme süresini yaklaşık 8 saatten 10 dakikaya indirdi; TPR 67.2%, TNR 86.6%, doğruluk 76.9% (Tablo 1).
- Sonuç 2: Uydurma kontrolü (non-fabrication checking) eklenmiş HHEM en yüksek TPR (78.9%) ve doğruluğa (82.2%) ulaştı, yalnız 1 saat ek süreyle (Tablo 1).
- Sonuç 3: Özetlemede HHEM tek başına zayıf: TPR 32.2%, doğruluk 55.8%; en iyi sonuç KnowHalu'nun (doğruluk 66.1%) (Tablo 2).
- Sonuç 4: Özetteki yerel halüsinasyonları yakalamak için özet parçalara bölünüp her parça ayrı doğrulanıyor (segment tabanlı doğrulama); bu TPR'yi artırıyor.
- Sonuç 5: Özetleme sıralamasında en iyi model gemma-7b-it (doğruluk 0.75, halüsinasyon skoru 0.21), en kötüsü Qwen2.5-1.5B (0.54, 0.40) (Tablo 3).
- Sonuç 6: 7B-9B büyüklüğündeki modeller genelde daha az halüsinasyon üretiyor, ama ilişki doğrusal değil: Qwen2.5-1.5B hem 0.5B hem 3B modelden daha dengesiz.
- Kısıtlar: KnowHalu+HHEM birleşimi asıl KnowHalu'yu geçemedi ve sorgu aşaması hâlâ yaklaşık 8 saat sürüyor.

MAKALELER ARASI KARŞILAŞTIRMA:
- 2603.22812 ve 2607.10476 ikisi de çok sayıda cevap örnekleyen yöntemlerin (ör. semantic entropy) yüksek maliyetini azaltmayı hedefliyor ve semantic entropy'yi geçtiklerini bildiriyor.
- 2606.06959 (OpenHalDet), birden çok cevap üretmenin maliyetli olduğunu ve doğrulukla birlikte maliyetin de raporlanması gerektiğini gösteriyor; bu, 2603.22812 ve 2607.10476'nın çıkış noktasıyla örtüşüyor.
- 2407.04121 (RelD) ve 2512.22416 (HHEM) ikisi de cevabı ayrı bir sınıflandırıcı modelle değerlendiriyor; RelD ELECTRA'yı kendi veri setinde eğitiyor, HHEM hazır bir değerlendirme modeli kullanıyor.
- 2607.10476 ve 2603.22812 token olasılıklarına erişim gerektirdiği için gray-box sınıfına giriyor; OpenHalDet'e göre bu sınıf white-box yöntemlerle rekabet edebiliyor.
- Makaleler farklı veri setleri, modeller ve metrikler kullandığı için (AUROC, doğruluk, TPR/TNR) sayıları doğrudan karşılaştırılamıyor; OpenHalDet tam olarak bu sorunu çözmeyi amaçlıyor.
