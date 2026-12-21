KONU: retrieval augmented generation evaluation

> NASIL DOLDURULUR (bu satırları silmene gerek yok, evaluate.py sadece "- " ile başlayan satırları okur)
> - Her satır TEK bir bilgi. Sayılar tablodan aynen alındı, tablo numarası parantez içinde.
> - PDF'ler: papers/retrieval_augmented_generation_evaluation/

[2309.15217] Ragas: Automated Evaluation of Retrieval Augmented Generation (2023)
Bakılacak yerler: Abstract, Table 1 (s.5), Conclusion. (Table 2-4 sadece örnek, sonuç değil.)
- Yöntem: Ragas, RAG sistemlerini insan etiketine veya referans cevaba ihtiyaç duymadan (reference-free) bir LLM'e sorarak puanlayan bir çerçeve; deneylerde gpt-3.5-turbo-16k kullanılıyor.
- Yöntem 2: Faithfulness, cevabı kısa ifadelere bölüp her ifadenin bağlamdan çıkarılabilir olup olmadığını LLM'e kontrol ettirerek hesaplanıyor (desteklenen ifade sayısı / toplam ifade).
- Yöntem 3: Answer relevance, cevaptan LLM ile sorular üretilip bunların asıl soruyla embedding benzerliğine bakılarak hesaplanıyor.
- Veri seti: Yazarlar WikiEval adlı yeni bir veri seti oluşturdu: 2022 sonrası olaylarla ilgili 50 Wikipedia sayfasından üretilmiş soru-bağlam-cevap üçlüleri, iki insan tarafından etiketlendi.
- Metrikler: Üç boyut ölçülüyor: faithfulness (cevap bağlama dayanıyor mu), answer relevance (cevap soruyu karşılıyor mu), context relevance (bağlam odaklı mı).
- Sonuç 1: İnsan değerlendirmesiyle uyumda Ragas faithfulness'ta 0.95, answer relevance'ta 0.78, context relevance'ta 0.70 doğruluk elde etti (Tablo 1).
- Sonuç 2: Ragas her üç boyutta da iki temel yöntemden (GPT Score: 0.72 / 0.52 / 0.63, GPT Ranking: 0.54 / 0.40 / 0.52) daha iyi (Tablo 1).
- Sonuç 3: Context relevance en zor boyut; ChatGPT özellikle uzun bağlamlarda önemli cümleleri seçmekte zorlanıyor.
- Kısıtlar: Değerlendirme küçük bir veri setinde (50 sayfa) ve tek bir LLM ile (gpt-3.5) yapıldı; answer relevance'taki düşük uyum iki cevap arasındaki farkların çok ince olmasına bağlanıyor.

[2504.17137] MIRAGE: A Metric-Intensive Benchmark for Retrieval-Augmented Generation Evaluation (2025)
Bakılacak yerler: Abstract, Table 1 (s.7), Table 2 (s.8), Table 3 (s.9), Conclusion. (Table 4-8 prompt/örnek; 9-11 ekler.)
- Yöntem: Bir LLM'in cevabı üç durumda karşılaştırılıyor: bağlamsız (base), yalnız doğru parçayla (oracle) ve doğru parça + gürültülü parçalarla (mixed); doğruluk exact match ile ölçülüyor.
- Veri seti: MIRAGE, PopQA, NQ, TriviaQA, IfQA ve DROP'tan süzülmüş 7,560 soru-cevap ve 37,800 belge parçasından oluşan küçük bir retrieval havuzu içeriyor.
- Veri seti 2: Otomatik etiketleri doğrulamak için 100 soru insanlara kontrol ettirildi; insanlar model etiketleriyle ortalama %95 uyuştu (Krippendorff alfa 0.85).
- Metrikler: Dört yeni "RAG uyumu" metriği: Noise Vulnerability, Context Acceptability, Context Insensitivity, Context Misinterpretation; dördünün toplamı 1.
- Sonuç 1: En iyi kombinasyon GPT-4o + nv-embed-v2: Top-5'te context acceptability 80.50, noise vulnerability 10.64 (Tablo 1).
- Sonuç 2: En kötü kombinasyon LLAMA2-7B + Contriever: Top-1'de noise vulnerability 47.63, context acceptability 35.33 (Tablo 1).
- Sonuç 3: Context insensitivity ve context misinterpretation retriever'dan bağımsız, yalnız LLM'e bağlı (ör. LLAMA2-7B için her ayarda 16.37 ve 0.67) (Tablo 1).
- Sonuç 4: Top-1'den Top-3'e geçmek genelde performansı artırıyor, Top-5 ise bazı modellerde (GPT-3.5, Llama-2-7B) ek gürültü nedeniyle düşüşe yol açıyor.
- Sonuç 5: Retriever'lar arasında nv-embed-v2 en iyi (Top-1 F1 73.92, Top-5 recall 96.41), Contriever en zayıf (Top-1 F1 39.82) (Tablo 2).
- Sonuç 6: Bağlamsız doğruluk düşük (LLAMA2-7B 6.60, GPT-4o 45.82) ama oracle bağlamla 82.96-91.14'e çıkıyor; retrieval küçük modellere en çok yarıyor (Tablo 3).
- Kısıtlar: Veri kirlenmesi riski, yalnız tek adımlı (single-hop) sorular, kaynak veri setleri arasında dengesizlik, oracle ayarında görevin fazla kolay olması ve az sayıda hatalı etiket.

[2309.01431] Benchmarking Large Language Models in Retrieval-Augmented Generation (2023)
Bakılacak yerler: Abstract, Table 1 (s.5), Table 3 (s.6), Table 5 ve Table 7 (s.7), Conclusion. (Çift numaralı tablolar hata örnekleri.)
- Yöntem: RAG için gereken dört yetenek ayrı test setleriyle ölçülüyor: gürültüye dayanıklılık, olumsuz reddetme (cevap yoksa reddetme), bilgi birleştirme ve karşı-olgusal (yanlış bilgiye) dayanıklılık.
- Veri seti: RGB (Retrieval-Augmented Generation Benchmark): güncel haber makalelerinden üretilmiş, İngilizce ve Çince, 600 temel soru + 200 bilgi birleştirme + 200 karşı-olgusal soru.
- Veri seti 2: Belgeler Google arama API'si ile toplanıp yoğun bir retrieval modeliyle sıralanıyor; her soruya 5 belge veriliyor. 6 LLM test edildi (ChatGPT, ChatGLM-6B, ChatGLM2-6B, Vicuna-7B, Qwen-7B-Chat, BELLE-7B).
- Metrikler: Doğruluk (exact match), reddetme oranı, hata tespit oranı ve hata düzeltme oranı.
- Sonuç 1: Gürültü arttıkça doğruluk düşüyor: ChatGPT İngilizcede gürültü 0'da 96.33'ten 0.8'de 76.00'ya, ChatGLM2-6B 91.33'ten 57.33'e iniyor (Tablo 1).
- Sonuç 2: Olumsuz reddetme zayıf: en yüksek reddetme oranı İngilizcede %45 ve Çincede %43.33 (ChatGPT, ChatGPT ile değerlendirilmiş Rej*) (Tablo 3).
- Sonuç 3: Bilgi birleştirme zor: gürültüsüz en yüksek doğruluk İngilizcede %60, Çincede %67; gürültü eklenince %43 ve %55'e düşüyor (Tablo 5).
- Sonuç 4: Modeller yanlış bilgiyi nadiren fark ediyor: belgelerde hata varken ChatGPT-en doğruluğu 89'dan 9'a düşüyor, hata tespit oranı yalnız 8 (Tablo 7).
- Sonuç 5: Gürültüdeki hata türleri: uzak bilgi, belirsiz kanıt ve kavram karışıklığı; bilgi birleştirmede birleştirme (%28), görmezden gelme (%28) ve hizalama (%6) hataları.
- Kısıtlar: Karşı-olgusal testte modellere uyarı veriliyor (yalnız bu durum ölçülüyor) ve yalnız doğruluğu %70'in üstünde olan modeller değerlendirildi; değerlendirilen modeller küçük ve 2023 dönemine ait.

[2505.04680] Retrieval Augmented Generation Evaluation for Health Documents (2025)
Bakılacak yerler: 45 sayfalık bir rapor. Abstract / Executive Summary, Table 1 (s.18), Table 2 (s.24) ve sonuç (conclusions) bölümü yeterli.
- Yöntem: Avrupa Komisyonu JRC'nin teknik raporu; sağlık belgelerini işlemek için RAGEv adlı bir referans RAG hattı (pipeline), değerlendirme araçları ve RAGEv-Bench adlı bir test seti sunuyor.
- Yöntem 2: Beş retrieval hattı karşılaştırılıyor: vektör arama, tam metin arama, yeniden sıralamalı hibrit arama, SHy (her belgeyi ayrı koleksiyon gibi ele alan hibrit) ve ColBERTv2; temel olarak RAG'siz (vanilla) LLM kullanılıyor (Tablo 1).
- Veri seti: Otomatik değerlendirme PubMedQA'nın açık erişimli 88 makalelik alt kümesinde (720 deney) yapıldı; ayrıca üç kullanım senaryosu (Horizon Research, Virtual Human Twin, Bacteriophages/AMR) uzmanlarca elle değerlendirildi.
- Metrikler: Evet/hayır cevaplarında doğruluk/precision, uzun cevaplarda ROUGE ve BERTScore, kullanılabilirlik testinde uzmanların 0-5 puanı.
- Sonuç 1: RAG eklemek, RAG'siz temel modele göre performansı belirgin biçimde artırıyor.
- Sonuç 2: En iyi hat SHy: evet/hayır sorularında ortalama 0.85 precision; uzun cevaplarda BERTScore F1 0.83, precision 0.79, recall 0.88.
- Sonuç 3: Uzman puanları koleksiyona göre değişiyor: Horizon Research 4.4, Bacteriophages 3.4, Virtual Human Twin 2.8 (0-5 ölçeği).
- Sonuç 4: BERTScore insan puanlarıyla anlamlı ve pozitif ilişkili (p = 0.001); ROUGE ise varyansı daha iyi yakalıyor.
- Sonuç 5: Test yalnız konuyla ilgili belgelerden oluşan koleksiyonlarla yapıldı; gürültülü, yalnız gürültü ve çelişkili koleksiyonlar gelecekteki çalışmaya bırakıldı (Tablo 2).
- Kısıtlar: Sistem sayısal değerleri, tablo ve şekilleri okumakta zorlanıyor, cevaplar eksiksiz değil ve gereksiz kaynak gösteriyor; her ifadenin uzman tarafından doğrulanması gerekiyor.

[2402.13178] Benchmarking Retrieval-Augmented Generation for Medicine (2024)
Bakılacak yerler: Abstract, Table 2 (s.3), Table 6 (s.5), Table 7 (s.6), Conclusion.
DİKKAT: Bu makalenin benchmark'ının adı da "MIRAGE" (tıbbi soru-cevap), ama 2504.17137'deki MIRAGE ile AYNI ŞEY DEĞİL.
Sistemin bu ikisini karıştırıp karıştırmadığına bakmak raporda güzel bir hata örneği olur.
- Yöntem: MedRAG araç seti 5 korpus (PubMed, StatPearls, Textbooks, Wikipedia ve hepsinin birleşimi MedCorp), 4 retriever (BM25, Contriever, SPECTER, MedCPT) ve 6 LLM'i birleştirerek 41 farklı RAG kombinasyonunu karşılaştırıyor; temel yöntem RAG'siz chain-of-thought.
- Veri seti: Tıbbi MIRAGE benchmark'ı 5 tıbbi soru-cevap veri setinden 7,663 çoktan seçmeli soru içeriyor: MMLU-Med, MedQA-US, MedMCQA, PubMedQA*, BioASQ-Y/N (Tablo 2).
- Metrikler: Çoktan seçmeli sorularda doğruluk (%); sıfır örnekli (zero-shot) ve seçenekler görülmeden yapılan retrieval (question-only retrieval) ayarında.
- Sonuç 1: MedRAG altı LLM'in doğruluğunu CoT'ye göre %18'e kadar artırıyor; GPT-3.5 ortalaması 60.69'dan 71.57'ye çıkıyor (Tablo 6).
- Sonuç 2: GPT-4 CoT ile 73.44, MedRAG ile 79.97 ortalama doğruluğa ulaşıyor ve en iyi model; MedRAG ile GPT-3.5 ve Mixtral GPT-4 (CoT) düzeyine geliyor (Tablo 6).
- Sonuç 3: MedCorp + RRF-4 kombinasyonu 71.57 ortalamayla en iyi sonucu veriyor; PubMed tüm görevlerde iyileşme sağlayan tek tekil korpus (Tablo 7).
- Sonuç 4: Retriever'lar arasında MedCPT ve BM25 en güçlüsü; retriever'ları RRF ile birleştirmek performansı artırıyor ama her zaman değil.
- Sonuç 5: Getirilen parça sayısıyla performans arasında log-doğrusal bir ilişki ve doğru parçanın bağlamın ortasında olduğunda doğruluğun düştüğü "lost-in-the-middle" etkisi gözlendi.
- Kısıtlar: Yalnız basit (vanilla) RAG mimarisi değerlendirildi, sadece çoktan seçmeli soru formatı kullanıldı ve retrieval yalnız PubMedQA* ile BioASQ-Y/N'de ölçülebildi.

MAKALELER ARASI KARŞILAŞTIRMA:
- 2309.15217 (Ragas) referans cevap gerektirmeden LLM ile puanlıyor; 2504.17137 (MIRAGE), 2309.01431 (RGB) ve 2402.13178 (tıbbi MIRAGE) ise doğru cevabı belli sorularla exact match / doğruluk ölçüyor.
- 2504.17137 ve 2402.13178 aynı "MIRAGE" adını taşıyor ama farklı benchmark'lar: biri genel Wikipedia soruları (7,560 soru), diğeri tıbbi çoktan seçmeli sorular (7,663 soru).
- 2309.01431 ve 2504.17137 ikisi de gürültülü belgelerin RAG'i bozduğunu gösteriyor; 2402.13178 da getirilen parça sayısı çok artınca performansın düşebildiğini buluyor.
- 2402.13178 ve 2505.04680 ikisi de sağlık/tıp alanında RAG'i değerlendiriyor ve RAG'in RAG'siz LLM'e göre performansı artırdığını buluyor.
- 2309.15217 (Ragas) ve 2505.04680 ikisi de LLM cevaplarını otomatik metriklerle ölçüp bu metriklerin insan değerlendirmesiyle uyumuna bakıyor.
