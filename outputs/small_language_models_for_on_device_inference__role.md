# Literature Review: Small language models for on-device inference

## Executive Summary

On-device deployment of Small Language Models (SLMs) offers significant advantages in user privacy, offline capability, and reduced cloud computing overhead. However, executing language models within the strict memory, compute, and latency constraints of edge devices presents fundamental design and system integration challenges [2411.05046, 2604.24636]. Recent research focuses on hardware-aware architecture search [2411.05046], domain-targeted pre-training and SFT [2411.09944], parameter-efficient multi-task adaptation [2512.02716], prompt-level guardrails against quantization vulnerabilities [2505.05619], and practical integration patterns in production mobile applications [2604.24636].

A central finding across these studies is that small, specialized language models—typically ranging from 125M to 4B parameters—can rival or exceed the performance of much larger models (e.g., 13B models or cloud-based LLM APIs) on targeted tasks such as system intent invocation [2411.05046], document assistance [2411.09944], and localized mental health prediction [2512.02716]. However, running SLMs on mobile platforms exposes critical hardware and operational friction: long-context memory exhaustion [2411.09944], character- and format-constraint violations [2604.24636], security risks stemming from model quantization [2505.05619], and substantial variance in prompt/decode execution speeds across hardware backends [2604.24636, 2512.02716].

---

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
| --- | --- | --- | --- | --- |
| [2411.05046] | Architectural search for hardware runtime-efficient transformers followed by 3-stage pre-training (Stable, Decay, SFT) for 0.5B and 1.5B models. | DCLM-baseline, StarCoderData, OpenWebMath, Dolma variants, MathInstruct, UltraChat, DroidCall, standard zero-shot benchmarks. | PhoneLM-0.5B avg score 60.43; PhoneLM-1.5B avg score 67.31; PhoneLM-1.5B-Call matches GPT-4o-mini on DroidCall (86.1% Soft Accuracy); prefill 81.47 tok/s, decode 58.08 tok/s. | not reported |
| [2411.09944] | Domain-specific pre-training on SlimPajama-627B and SFT on DocAssist (~83K documents) for SLMs spanning 125M to 1B parameters. | SlimPajama-627B, DocAssist (summarization, QA, question suggestion). | SlimLM-125M task avg 0.4052 (vs SmolLM-135M-Instruct 0.3694); SlimLM-1B task avg 0.5182 (vs Qwen2-1.5B 0.5396); 100% intent classification accuracy. | Inference speed degrades with longer context; model failure or memory limits hit at ~1,000 context tokens. |
| [2604.24636] | Longitudinal practitioner case study (5-day sprint) integrating Gemma 4 E2B and Qwen3 0.6B into an Android game via LiteRT-LM. | Curated word lists. | Gemma 4 E2B: ~400 tok/s prefill, ~30 tok/s decode, ~10s init; Qwen3 0.6B: ~200 tok/s prefill, ~35 tok/s decode, ~5s init; taxonomized 5 integration failure categories (F1–F5). | Evaluated on a single device (Pixel 7 Pro CPU); sprint estimates rather than controlled trials; single-developer context. |
| [2505.05619] | LiteLMGuard: Lightweight, model-agnostic on-device guardrail using an ELECTRA classifier for real-time prompt answerability filtering. | Answerable-or-Not dataset, AdvBench (ADB), Behaviors (BEH). | ELECTRA accuracy 97.75%, F1 97.80%; on-device latency ~135 ms (lowest 104.54 ms on Samsung S21); >85% defense rate against harmful prompts. | Limited by scope and size of Answerable-or-Not dataset; assumes prompt answerability classification is sufficient for filtering. |
| [2512.02716] | Menta: Multi-task LoRA fine-tuning of Qwen3-4B using a balanced accuracy loss across six social media mental health classification tasks. | Public anonymized datasets across 6 mental health tasks. | 15.2% average task improvement over non-tuned SLMs; matches/surpasses 13B models on Task 1 (BACC 0.82) and Task 2 (BACC 0.80); RAM usage ~3 GB on iPhone 15 Pro Max. | Evaluated on public anonymized datasets rather than clinical settings; lacks clinical, multimodal, and cross-lingual validation. |

---

## Datasets & Benchmarks

On-device SLM research relies on a combination of general foundation benchmarks, specialized task-oriented datasets, and safety/jailbreak evaluation suites:

1. **General Pre-training & Zero-Shot Benchmarks**:
   PhoneLM [2411.05046] constructs its pre-training pipeline using web data (DCLM-baseline), code (StarCoderData, The Stack Smol), mathematics (OpenWebMath, Dolma-algebraic), and academic text (Dolma-arxiv, Dolma-pes2o). General capabilities are benchmarked on standard zero-shot NLP suites: HellaSwag, WinoGrande, PIQA, SciQ, BoolQ, ARC Easy, and ARC Challenge [2411.05046]. SlimLM [2411.09944] relies on SlimPajama-627B for pre-training.

2. **Task-Specific & Mobile Application Datasets**:
   - *Android Function Calling*: PhoneLM uses DroidCall to evaluate natural language mobile intent invocation, where PhoneLM-1.5B-Call achieves 75.0% Accuracy and 86.1% Soft Accuracy [2411.05046].
   - *Document Assistance*: SlimLM introduces DocAssist, comprising ~83K pre-processed documents (mean token count 879 ± 252) annotated for summarization (SUMM), question suggestion (QS), and question answering (QA) [2411.09944]. Performance is measured using BLEU, ROUGE-1/2/L, STS Score, GEval, and Diversity metrics [2411.09944].
   - *Mental Health Prediction*: Menta evaluates multi-task mental health classification across six anonymized public social media datasets covering depression, stress, and suicidality using Accuracy and Balanced Accuracy (BACC) [2512.02716].
   - *Mobile Game Integration*: The Palabrita case study evaluates SLM generation against curated word lists to measure word-length constraint violation rates [2604.24636].

3. **Guardrail & Security Datasets**:
   LiteLMGuard creates an *Answerable-or-Not* dataset to train prompt-level intent classifiers [2505.05619]. Robustness against quantization vulnerabilities and jailbreak attempts is evaluated using AdvBench (ADB) and Behaviors (BEH) under Direct Instructions, DeepInception, and AutoDAN attack vectors [2505.05619].

---

## Agreements and Conflicting Findings

### Key Points of Agreement
- **Task Specialization Outperforms Scale**: Domain-specific instruction tuning or LoRA multi-task adaptation allows SLMs (1.5B to 4B parameters) to match or outperform significantly larger models. Menta (4B) achieves higher balanced accuracy on depression and stress tasks (Task 1 BACC 0.82 ± 0.01; Task 2 BACC 0.80 ± 0.04) than 13B LLMs such as Mental-Alpaca (0.78 ± 0.01) and Mental-FLAN-T5 (0.76 ± 0.00), while consuming only ~3 GB RAM [2512.02716]. Similarly, PhoneLM-1.5B-Call achieves 86.1% Soft Accuracy on DroidCall, equaling GPT-4o-mini [2411.05046].
- **Pre-processing and Prompt/Intent Structuring**: Converting unstructured multi-task queries into structured intent classification formats yields exceptionally high reliability. SlimLM models (125M to 450M) achieve 100.00% intent classification accuracy on DocAssist after fine-tuning [2411.09944].

### Conflicting Findings & Discrepancies

#### 1. Input Processing Throughput (ITPS) and Scaling Across Prompt Lengths
- **Data Conflict**: 
  - Menta [2512.02716] reports extremely high input token throughput (ITPS) on an iPhone 15 Pro Max: Qwen-3 (4B) achieves ITPS ranging from 2930.2 /s to 5550.0 /s, and Menta (4B) reaches 6031.4 /s on Task 5. Phi-4 Mini (3.8B) achieves ITPS between 723.1 /s and 1097.0 /s [2512.02716].
  - Conversely, Palabrita [2604.24636] records CPU-based prefill throughput of ~400 tok/s for Gemma 4 E2B (~2.6B) and ~200 tok/s for Qwen3 0.6B on a Google Pixel 7 Pro.
  - SlimLM [2411.09944] reports drastically lower input token throughput on a Samsung Galaxy S24: Qwen2-0.5B-Instruct achieves 23.84 tok/s on single questions, dropping to 19.74 tok/s at 800 tokens (4 chunks), while larger models like Phi-3.5-mini-instruct process at only 0.88 tok/s to 1.05 tok/s.
- **Underlying Reasons**: These disparities arise from differences in target execution backends (Apple Neural Engine/GPU hardware acceleration vs. Android CPU fallback in LiteRT-LM), runtime framework implementations, model parameter quantization levels, and exact prompt token context sizes evaluated.

#### 2. Raw SLM Generation Reliability vs. Fine-Tuned Output Precision
- **Data Conflict**:
  - In controlled, fine-tuned settings, SLMs demonstrate strong instruction adherence. SlimLM-125M achieves an overall task score of 0.4052 on document tasks [2411.09944], and PhoneLM-1.5B-Call reaches 75.0% exact accuracy on function calling [2411.05046].
  - In real-world application integration, zero-shot/instruct SLMs fail frequently on output formatting and fine-grained text constraints. Integrating Gemma 4 E2B and Qwen3 0.6B into Palabrita resulted in a 30–50% word-length constraint violation rate (F2), forcing developers to strip SLMs of direct word generation responsibilities and pivot strictly to generating hints based on pre-curated word lists [2604.24636].
- **Underlying Reasons**: SFT models trained on rigid schemas (e.g., JSON function calls or standardized intent templates) perform well within trained distributions, whereas general-purpose instruct SLMs struggle with fine-grained character counting or strict runtime length constraints during open-ended inference.

---

## Open Challenges

1. **Long-Context and Memory Bottlenecks on Mobile Hardware**:
   Inference speed decreases noticeably as input context increases [2411.09944]. When contexts reach ~1,000 tokens (5 chunks), smaller SLMs fail to complete execution runs, while larger models encounter strict device memory boundaries [2411.09944]. In production applications, model initialization times (5–10 s) and generation delays can cause 1–3 minute UI blocks (F4 latency incompatibility) [2604.24636].

2. **Quantization-Induced Safety Vulnerabilities**:
   Compressing SLMs via quantization for edge deployment inadvertently compromises safety boundaries, leading models to fulfill harmful prompts without complex adversarial jailbreaks [2505.05619]. While guardrails like LiteLMGuard achieve over 85% defense rates with low latency (~135 ms) [2505.05619], they rely on prompt answerability classification assumptions and dataset-bounded classifiers.

3. **Integration Failure Modes in Application Codebases**:
   Practitioner analysis identifies five systematic failure categories when deploying SLMs on-device: output format violations (F1), character/length constraint violations (F2), context quality degradation over 3–5 generations (F3), latency incompatibilities (F4), and inter-family model selection instability (F5) [2604.24636]. Current SLMs under 3B parameters cannot reliably drive game logic or complex UI state independently without architectural mitigations or framework-level constrained decoding [2604.24636].

4. **Clinical Safety and Ethical Validation**:
   Domain-specific SLMs like Menta show high statistical accuracy on anonymized social media datasets, but lack validation in real-world clinical environments [2512.02716]. Evaluating clinical safety, ethical compliance, longitudinal reliability, and cross-lingual performance remains an unaddressed requirement before on-device mental health monitoring can be deployed in practice [2512.02716].

## References
- [2411.05046] Rongjie Yi, Xiang Li, Weikai Xie et al. (2024). *PhoneLM:an Efficient and Capable Small Language Model Family through Principled Pre-training*. arXiv:2411.05046.
- [2411.09944] Thang M. Pham, Phat T. Nguyen, Seunghyun Yoon et al. (2024). *SlimLM: An Efficient Small Language Model for On-Device Document Assistance*. arXiv:2411.09944.
- [2604.24636] William Oliveira (2026). *Less Is More: Engineering Challenges of On-Device Small Language Model Integration in a Mobile Application*. arXiv:2604.24636.
- [2505.05619] Kalyan Nakka, Jimmy Dani, Ausmit Mondal et al. (2025). *LiteLMGuard: Seamless and Lightweight On-Device Guardrails for Small Language Models against Quantization Vulnerabilities*. arXiv:2505.05619.
- [2512.02716] Tianyi Zhang, Xiangyuan Xue, Lingyan Ruan et al. (2025). *Menta: A Small Language Model for On-Device Mental Health Prediction*. arXiv:2512.02716.
