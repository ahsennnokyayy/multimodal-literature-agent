# Literature Review: Small language models for on-device inference

## Executive Summary

Small language models (SLMs) have emerged as a primary focus for bringing generative artificial intelligence directly to edge hardware [2411.05046], [2604.24636]. Recent advancements target the entire lifecycle of on-device deployment, spanning runtime-aware transformer architecture search [2411.05046], task-specific model compression and domain fine-tuning [2411.09944], [2512.02716], mobile application integration engineering [2604.24636], and lightweight safety guardrails designed to prevent quantization vulnerabilities [2505.05619]. 

Current literature highlights a tension between academic benchmark performance and practical mobile execution [2411.05046], [2604.24636]. While SLMs with parameters ranging from 125M to 4B demonstrate competitive accuracy against larger models on specialized tasks—such as document assistance [2411.09944], mental health screening [2512.02716], and function calling [2411.05046]—real-world deployments face severe constraint violation rates, long-context memory limits, and hardware-dependent throughput variation [2411.09944], [2604.24636]. Lightweight auxiliary classifiers like LiteLMGuard can mitigate quantization risks in ~104–155 ms [2505.05619], but broader engineering challenges around constrained generation, runtime memory, and clinical validation remain critical open problems [2411.09944], [2604.24636], [2512.02716].

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
| --- | --- | --- | --- | --- |
| [2411.05046] | Architecture search before pre-training + multi-stage training (Stable, Decay, SFT) for 0.5B and 1.5B models | DCLM-baseline, StarCoderData, OpenWebMath, Dolma, DroidCall, standard zero-shot benchmarks | PhoneLM-1.5B achieves 67.31 avg benchmark score; PhoneLM-1.5B-Call matches GPT-4o-mini with 86.1% Soft Accuracy on DroidCall | Not reported |
| [2411.09944] | Pre-training SLMs (125M–1B) on SlimPajama-627B followed by fine-tuning on DocAssist | SlimPajama-627B, DocAssist | SlimLM-125M achieves 0.4052 avg score across document tasks, outperforming SmolLM-135M-Instruct (0.3694) | Speed decreases as context increases; models encounter memory/completion failures at ~1,000 tokens |
| [2604.24636] | 5-day longitudinal practitioner case study integrating Gemma 4 E2B & Qwen3 0.6B into Android app via LiteRT-LM | Curated word lists | Gemma 4 E2B achieved ~400 tok/s prefill, ~30 tok/s decode on Pixel 7 Pro CPU; taxonomized 5 integration failure categories (F1–F5) | Single-device evaluation; failure frequencies are rapid-sprint estimates rather than controlled experiments |
| [2505.05619] | Prompt-level classification guardrail (ELECTRA) to intercept unanswerable/harmful queries before quantized SLM execution | Answerable-or-Not dataset, AdvBench, Behaviors | ELECTRA achieves 97.75% accuracy; >85% defense-rate on-device with ~135 ms average latency | Limited by the scope/size of the Answerable-or-Not dataset; assumes prompt answerability classification is sufficient |
| [2512.02716] | Multi-task LoRA fine-tuning of Qwen3-4B backbone with balanced accuracy loss across six tasks | Public anonymized mental health datasets | Menta (4B) outperforms 13B LLMs on Task 1 (BACC 0.82) and Task 2 (BACC 0.80); uses ~3GB RAM on iPhone 15 Pro Max | Evaluated on public datasets rather than clinical settings; lacks clinical safety, longitudinal, and ethical validation |

## Datasets & Benchmarks

On-device SLM evaluations utilize a combination of standard pre-training corpora, task-specific instruction datasets, specialized application benchmarks, and real-world hardware deployment environments:

- **General Pre-training & Zero-Shot Benchmarks**: Large web and domain datasets such as SlimPajama-627B [2411.09944], DCLM-baseline, StarCoderData, OpenWebMath, and Dolma [2411.05046] serve as primary pre-training sources. Pre-trained SLMs are benchmarked on standard zero-shot capability evaluations including HellaSwag, WinoGrande, PIQA, SciQ, BoolQ, and ARC (Easy/Challenge) [2411.05046]. PhoneLM-0.5B scored 60.43 average across these benchmarks, while PhoneLM-1.5B achieved 67.31 [2411.05046].
- **Task-Specific Fine-Tuning Benchmarks**:
  - *Android Intent Invocation*: Evaluated via the DroidCall test set, where PhoneLM-1.5B-Call attained 75.0% Accuracy and 86.1% Soft Accuracy, matching GPT-4o-mini (86.1% Soft Accuracy) [2411.05046].
  - *Document Assistance*: Evaluated using the custom DocAssist dataset (~83K documents) across summarization (SUMM), question answering (QA), and question suggestion (QS) [2411.09944]. Performance is measured using BLEU, ROUGE-1/2/L, STS Score, GEval, and Diversity [2411.09944].
  - *Mental Health Screening*: Evaluated across six classification tasks covering depression, stress, and suicidality using anonymized social media datasets [2512.02716]. Key evaluation metrics include Accuracy and Balanced Accuracy (BACC) [2512.02716].
- **Safety & Guardrail Datasets**: LiteLMGuard utilizes the Answerable-or-Not dataset for model training, evaluating defense efficacy against harmful prompt sets such as AdvBench (ADB) and Behaviors (BEH), including adversarial variants like DeepInception and AutoDAN [2505.05619].
- **Hardware Benchmarks**: Inference speed and resource efficiency are measured across physical mobile hardware:
  - *Samsung Galaxy S24*: Used to evaluate SlimLM (125M–1B), recording Input Tokens Per Second (ITPS), Output Tokens Per Second (OTPS), Time-to-First-Token (TTFT), and total runtime [2411.09944].
  - *Google Pixel 7 Pro (Tensor G2, 12 GB RAM)*: Evaluated via LiteRT-LM CPU backend for Gemma 4 E2B (~400 tok/s prefill, ~30 tok/s decode, ~10 s initialization time) and Qwen3 0.6B (~200 tok/s prefill, ~35 tok/s decode, ~5 s initialization time) [2604.24636].
  - *iPhone 15 Pro Max*: Evaluated for Menta (4B), recording ITPS up to 6031.4 /s on Task 5, TTFT of 3.08–6.01s, and RAM utilization between 2.94 GB and 3.04 GB [2512.02716].
  - *Samsung S21, Pixel 8, OnePlus 12*: Used to measure guardrail overhead, recording average latencies between 104.54 ms and 156.64 ms [2505.05619].

## Agreements and Conflicting Findings

### Areas of Agreement

1. **Domain Fine-Tuning Outperforms General Model Scale**: Fine-tuning smaller models on target datasets consistently allows them to match or exceed much larger general-purpose models [2411.09944], [2512.02716]. SlimLM-1B approaches Qwen2-1.5B-Instruct on document assistance tasks (0.5182 vs 0.5396 average score) [2411.09944]. Similarly, the 4B parameter Menta model achieves higher Balanced Accuracy on Task 1 (0.82 vs 0.80) and Task 2 (0.80 vs 0.78) compared to 13B parameter models (Mental-FLAN-T5 and Mental-Alpaca) despite being ~3.25x smaller [2512.02716].
2. **Strict High Pre-filling Throughput vs. Slower Generation**: Multiple studies report that on-device execution yields high prefilling/input processing speeds (ITPS) but constrained decoding/output speeds (OTPS) [2411.05046], [2604.24636], [2512.02716]. PhoneLM-1.5B achieves 81.47 tok/s prefill vs 58.08 tok/s decode [2411.05046]. Menta (4B) achieves up to 6031.4 ITPS on an iPhone 15 Pro Max, but its output generation speed drops to 1.3–1.8 OTPS [2512.02716].

### Conflicting Findings & Explanations

1. **Prefill Throughput Scaling across Model Sizes**:
   - *Conflict*: In the Mobile app integration study [2604.24636], Gemma 4 E2B (~2.6B parameters) demonstrates twice the prefill speed (~400 tok/s) of the smaller Qwen3 0.6B (~200 tok/s) on a Google Pixel 7 Pro CPU backend. Conversely, benchmark comparisons in SlimLM [2411.09944] show ITPS monotonically decreasing as model size increases (e.g., at 200 input tokens on mobile hardware, SmolLM-135M achieves 167.80 ITPS, SmolLM-360M achieves 28.42 ITPS, and Qwen2-1.5B drops to 3.86 ITPS).
   - *Explanation*: The discrepancies stem from differences in runtime frameworks, CPU/GPU execution engines, tensor memory layout optimizations, and model archtecture configurations (e.g., hidden dimension vs layer depth setups explored in [2411.05046] vs baseline architectures) [2411.05046], [2411.09944], [2604.24636].

2. **Benchmark Success vs. Production Reliability**:
   - *Conflict*: Standard evaluations report near-perfect accuracy for SLMs on intent classification and structured tasks (e.g., SlimLM achieving 100.00% intent classification accuracy [2411.09944] and PhoneLM-1.5B-Call reaching 75.0% accuracy on DroidCall [2411.05046]). However, the real-world application study [2604.24636] observed a 30–50% word-length constraint violation rate (Failure Category F2) when relying on raw SLMs (Gemma 4 E2B, Qwen3 0.6B) to generate constrained output fields.
   - *Explanation*: Benchmark settings evaluate structured, multi-choice, or isolated SFT dataset formats [2411.05046], [2411.09944], whereas production applications expose SLMs to multi-constraint generation without engine-level constrained decoding framework enforcement, causing severe quality degradation [2604.24636].

## Open Challenges

1. **Context Length Degradation and Memory Constraints**: Extending SLM context windows leads to severe execution slowdowns and memory crashes on mobile hardware [2411.09944]. Input contexts reaching ~1,000 tokens (5 chunks) cause smaller models to fail execution runs and larger models to trigger out-of-memory (OOM) limits on modern devices like the Samsung Galaxy S24 [2411.09944].
2. **Unconstrained Generation and Output Format Failure Modes**: Mobile app practitioners identified five systematic failure categories when deploying SLMs: output format violations (F1), constraint violations (F2), context quality degradation (F3), latency incompatibility (F4), and model selection instability (F5) [2604.24636]. Current mobile frameworks (e.g., LiteRT-LM) lack built-in constrained decoding mechanisms, forcing developers to dramatically reduce LLM responsibility (e.g., reducing 7 output fields down to simple hint generation) [2604.24636].
3. **Clinical Safety and Real-World Validation**: Specialized SLMs trained for sensitive domains such as mental health monitoring (e.g., Menta) are evaluated on anonymized public datasets rather than real clinical environments [2512.02716]. The lack of clinical validation, cross-lingual testing, and interpretability bounds presents safety and ethical barriers to real-world deployment [2512.02716].
4. **Quantization Safety and Unified Defense Integration**: Quantizing SLMs to fit mobile memory limits introduces security vulnerabilities, rendering models susceptible to harmful prompt responses [2505.05619]. While guardrails like LiteLMGuard offer prompt-level filtering with ~135 ms latency [2505.05619], integrating real-time guardrails with runtime-constrained decoding engines without exceeding mobile memory and battery envelopes remains an unresolved challenge [2505.05619], [2604.24636].

## References
- [2411.05046] Rongjie Yi, Xiang Li, Weikai Xie et al. (2024). *PhoneLM:an Efficient and Capable Small Language Model Family through Principled Pre-training*. arXiv:2411.05046.
- [2411.09944] Thang M. Pham, Phat T. Nguyen, Seunghyun Yoon et al. (2024). *SlimLM: An Efficient Small Language Model for On-Device Document Assistance*. arXiv:2411.09944.
- [2604.24636] William Oliveira (2026). *Less Is More: Engineering Challenges of On-Device Small Language Model Integration in a Mobile Application*. arXiv:2604.24636.
- [2505.05619] Kalyan Nakka, Jimmy Dani, Ausmit Mondal et al. (2025). *LiteLMGuard: Seamless and Lightweight On-Device Guardrails for Small Language Models against Quantization Vulnerabilities*. arXiv:2505.05619.
- [2512.02716] Tianyi Zhang, Xiangyuan Xue, Lingyan Ruan et al. (2025). *Menta: A Small Language Model for On-Device Mental Health Prediction*. arXiv:2512.02716.
