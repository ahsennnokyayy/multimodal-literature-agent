# Literature Review: Small language models for on-device inference

## Executive Summary

Deploying Small Language Models (SLMs) for on-device inference on mobile hardware requires balancing computational throughput, memory footprint, generation quality, and domain safety. Recent research addresses these constraints through multi-stage pre-training and hardware-aware architecture search [2411.05046], task-specific fine-tuning [2411.09944, 2512.02716], specialized real-time safety guardrails [2505.05619], and empirical software engineering adaptations [2604.24636]. 

Collectively, these works demonstrate that sub-5B SLMs can rival or surpass significantly larger baseline models (such as 13B Parameter LLMs or cloud endpoints) across targeted tasks like document assistance [2411.09944], system function calling [2411.05046], and specialized mental health prediction [2512.02716]. However, practical integration reveals persistent engineering bottlenecks, including rapid degradation under long context lengths [2411.09944], high structural output violation rates [2604.24636], and quantization-induced safety vulnerabilities that necessitate auxiliary filtering modules [2505.05619].

---

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
|---|---|---|---|---|
| [2411.05046] | Hardware-aware transformer architecture search followed by multi-stage pre-training (Stable, Decay, SFT) to optimize runtime efficiency. | DCLM-baseline, StarCoderData, OpenWebMath, Dolma variants, DroidCall, standard benchmarks | PhoneLM-1.5B achieves 67.31 avg zero-shot score; PhoneLM-1.5B-Call reaches 75.0% Accuracy / 86.1% Soft Accuracy on DroidCall; 81.47 tok/s prefill throughput. | Hardware runtime optimizations focused on specific benchmark configurations; limitations not explicitly reported. |
| [2411.09944] | Pre-training SLMs (125M–1B) on SlimPajama-627B and fine-tuning on DocAssist (~83K synthetic multi-task document instances). | SlimPajama-627B, DocAssist | SlimLM-125M obtains 0.4052 avg score (outperforming SmolLM-135M at 0.3694); SlimLM-1B reaches 0.5182 avg score; 100% Intent Classification accuracy. | Inference speed degrades sharply as context increases; crashes or OOM errors occur near ~1,000 tokens (5 chunks). |
| [2604.24636] | Longitudinal practitioner case study integrating SLMs (Gemma 4 E2B, Qwen3 0.6B) into an Android game via LiteRT-LM framework across a 5-day sprint. | Curated word lists | Gemma 4 E2B: ~400 tok/s prefill, ~30 tok/s decode on Pixel 7 Pro CPU. Unconstrained SLMs exhibited 30–50% format/constraint failure rates, forcing architecture shift to hint-only generation. | Single-device benchmark (Pixel 7 Pro); failure rates estimated from rapid development rather than controlled trials; single-developer setting. |
| [2505.05619] | On-device lightweight prompt guardrail using an ELECTRA classifier fine-tuned to block unanswerable/harmful queries before reaching quantized SLMs. | Answerable-or-Not dataset, AdvBench (ADB), Behaviors (BEH) | ELECTRA classifier achieves 97.75% accuracy and 97.80% F1; >85% defense-rate against harmful prompts on-device with ~104–155 ms latency. | Guardrail performance constrained by scope of Answerable-or-Not dataset; assumes binary prompt answerability is sufficient for safety. |
| [2512.02716] | Multi-task LoRA fine-tuning of Qwen3-4B backbone with balanced accuracy loss across 6 mental health prediction tasks. | 6 anonymized public mental health datasets | Menta (4B) achieves 15.2% avg improvement over baseline SLMs, outperforming 13B LLMs on depression/stress tasks while drawing ~3GB RAM on iPhone 15 Pro Max. | Tested solely on anonymized public social media datasets without clinical trial validation, limiting immediate real-world deployment safety conclusions. |

---

## Datasets & Benchmarks

The literature utilizes a combination of large-scale pre-training corpora, task-specific downstream datasets, safety/adversarial benchmarks, and zero-shot reasoning benchmarks.

### Pre-training and General Domain Data
* **Pre-training Corpora:** PhoneLM [2411.05046] leverages web text from DCLM-baseline (1.35T tokens), code from StarCoderData (112.75B tokens), mathematical text from OpenWebMath (13.25B) and Dolma-algebraic (12.75B), alongside Dolma-arxiv and Dolma-pes2o. SlimLM [2411.09944] relies on SlimPajama-627B for foundational language capabilities across its 125M–1B model suite.

### Specialized and Downstream Task Datasets
* **Document Assistance (DocAssist):** Developed by [2411.09944], DocAssist contains ~83K synthetic annotations generated via a commercial LLM to evaluate text summarization (SUMM), question answering (QA), question suggestion (QS), and intent classification for on-device document processing.
* **On-Device Function & Intent Invocation (DroidCall):** PhoneLM [2411.05046] evaluates Android system action invocation using DroidCall, measuring exact Accuracy and Soft Accuracy against function-calling schemas.
* **Mental Health Classification:** Menta [2512.02716] aggregates six publicly available anonymized social media datasets targeting depression, stress, and suicidality risk assessment across multi-task classification pipelines.
* **Mobile App Gameplay Lists:** [2604.24636] employs curated Portuguese word lists to measure constraint adherence (word length, language consistency) during interactive mobile application execution.

### Safety, Guardrailing, and General Benchmarks
* **Safety & Adversarial Sets:** LiteLMGuard [2505.05619] introduces the *Answerable-or-Not dataset* for training prompt-level filtering classifiers and evaluates safety defense rates against jailbreak/harmful prompt benchmarks including AdvBench (ADB) and Behaviors (BEH).
* **Standard Zero-Shot Benchmarks:** PhoneLM [2411.05046] assesses standard reasoning capability via HellaSwag, WinoGrande, PIQA, SciQ, BoolQ, ARC Easy, and ARC Challenge.

---

## Agreements and Conflicting Findings

### Key Agreements
1. **Parameter Efficiency over Scale:** Fine-tuning or hardware-aware pre-training enables sub-5B SLMs to surpass much larger un-tuned baseline models. Menta-4B [2512.02716] outperforms 13B models (Mental-FLAN-T5 and Mental-Alpaca) on depression and stress prediction while using ~3.25x less memory. Similarly, SlimLM-125M [2411.09944] outperforms SmolLM-135M-Instruct across document tasks.
2. **On-Device Runtime & Memory Limits:** Mobile hardware environments impose strict compute envelopes. Real-world profiling shows that RAM usage must remain around 3GB for smooth execution [2512.02716], while initialization delays (5–10s) and slow prefill/decode loops directly impair user experience if unsupported by native execution frameworks like LiteRT-LM [2604.24636].

### Conflicting Findings and Structural Divergences
1. **Tool-Calling Accuracy vs. Free-Form Output Reliability:** 
   * Benchmark-driven evaluations report high accuracy in structured intent execution. PhoneLM-1.5B-Call [2411.05046] achieves 75.0% Accuracy and 86.1% Soft Accuracy on DroidCall, while SlimLM [2411.09944] reports 100% intent classification accuracy.
   * In contrast, real-world application integration studies [2604.24636] highlight critical failure modes (F1/F2 format and constraint violations), where unconstrained SLMs (Gemma 4 E2B, Qwen3 0.6B) suffered 30–50% word-length constraint violation rates, forcing developers to strip LLM responsibilities down to simple hint generation based on pre-validated curated word lists.
2. **Internal Guardrailing vs. External Filtering:** 
   * Menta [2512.02716] handles sensitive domain prediction (mental health) entirely inside the SLM via multi-task LoRA fine-tuning and loss weighting.
   * LiteLMGuard [2505.05619] argues that post-training quantization degrades an SLM's internal alignment, causing models to answer harmful queries directly. Consequently, LiteLMGuard advocates for a separate, lightweight external classifier (ELECTRA) operating prior to SLM inference, achieving over 85% defense rates with ~135 ms overhead.
3. **Context Length Scaling Vulnerabilities:** 
   * While architectures like PhoneLM [2411.05046] optimize layer/head dimensions for high prefill speeds (81.47 tok/s), empirical testing in document assistance [2411.09944] demonstrates that SLM inference throughput drops drastically as prompt context scales, leading to out-of-memory (OOM) failures or execution stalls when context approaches 1,000 tokens on flagship smartphones (Samsung Galaxy S24).

---

## Open Challenges

1. **Context Window Scaling on Mobile Hardware:** Existing SLMs struggle to process inputs approaching or exceeding 1,000 tokens without severe decoding slowdowns or memory exhaustion [2411.09944]. Developing hardware-friendly KV-cache compression and long-context prefilling techniques remains essential.
2. **Structural & Format Constraint Enforcement:** Unassisted SLMs frequently break JSON schemas, code-block boundaries, and length constraints during decoding [2604.24636]. Integrating lightweight, framework-level constrained decoding (grammars/regex guidance) onto mobile runtimes without adding execution latency is a critical open requirement.
3. **Quantization Safety & Alignment Vulnerabilities:** Quantizing models down to 2–4 bit formats for mobile deployment bypasses default alignment safeguards [2505.05619]. Real-time, model-agnostic guardrails like LiteLMGuard address this at the prompt stage (~104–155 ms latency), but safeguarding against complex multi-turn jailbreaks on-device remains an unsolved problem.
4. **Clinical, Safety, and Cross-Domain Generalization:** Domain-specific SLMs such as Menta [2512.02716] demonstrate strong performance on public datasets, but lack clinical safety validation, multimodal integration (e.g., audio/visual cues), and cross-lingual robustness necessary for real-world deployment.
5. **Cross-Platform Framework Standardization:** Integrating SLMs into production mobile apps involves significant framework fragmentation [2604.24636]. Discrepancies across LiteRT-LM, MLC LLM, and native OS APIs (such as AICore/Gemini Nano) regarding model format, backend execution (CPU vs. GPU vs. NPU), and sampler configuration present substantial adoption hurdles for mobile developers.

## References
- [2411.05046] Rongjie Yi, Xiang Li, Weikai Xie et al. (2024). *PhoneLM:an Efficient and Capable Small Language Model Family through Principled Pre-training*. arXiv:2411.05046.
- [2411.09944] Thang M. Pham, Phat T. Nguyen, Seunghyun Yoon et al. (2024). *SlimLM: An Efficient Small Language Model for On-Device Document Assistance*. arXiv:2411.09944.
- [2604.24636] William Oliveira (2026). *Less Is More: Engineering Challenges of On-Device Small Language Model Integration in a Mobile Application*. arXiv:2604.24636.
- [2505.05619] Kalyan Nakka, Jimmy Dani, Ausmit Mondal et al. (2025). *LiteLMGuard: Seamless and Lightweight On-Device Guardrails for Small Language Models against Quantization Vulnerabilities*. arXiv:2505.05619.
- [2512.02716] Tianyi Zhang, Xiangyuan Xue, Lingyan Ruan et al. (2025). *Menta: A Small Language Model for On-Device Mental Health Prediction*. arXiv:2512.02716.
