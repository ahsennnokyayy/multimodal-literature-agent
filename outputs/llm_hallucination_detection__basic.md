# Literature Review: LLM hallucination detection

## Executive Summary

Hallucination detection in Large Language Models (LLMs)—identifying when generated text unfaithfully deviates from input context or factual reality—has evolved into a critical research area. Recent literature establishes a clear spectrum of detection strategies categorized by the level of model access required: black-box (text output and sample-consistency based), gray-box (token probability and predictive entropy based), and white-box (internal hidden state and layer probe based) [2606.06959]. 

Earlier detection paradigms heavily relied on exhaustive multi-sample semantic consistency (e.g., standard Semantic Entropy or SelfCheckGPT), which incurs prohibitive computational overhead with expansion ratios exceeding $10\times$ [2607.10476] and hundreds of additional generated tokens per query [2606.06959]. To address these efficiency bottlenecks and evaluation gaps, recent advancements focus on four main frontiers:
1. **Adaptive Stochastic Sampling:** Dynamic Bayesian estimation frameworks that adjust sampling budgets according to query complexity, reducing computational requirements by approximately 50% while improving detection accuracy [2603.22812].
2. **Active Active Decoding & Perturbation:** Deterministic methods such as Diversion Decoding that actively challenge model generations during decoding to assess factual stability with minimal response expansion [2607.10476].
3. **Discriminative Classification & Retrieval:** Specialized lightweight classifiers (e.g., HHEM with non-fabrication checking [2512.22416]) and robust discriminators (e.g., RelD trained on composite dialogue metrics [2407.04121]) that evaluate factual reliability independently of LLM-as-a-judge latency.
4. **Unified Benchmarking:** Standardized, access-aware frameworks like OpenHalDet that evaluate detector performance across diverse downstream tasks ranging from traditional open-domain QA to code synthesis, agent tool invocation, and mathematical reasoning [2606.06959].

---

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
|---|---|---|---|---|
| [2606.06959] | Unified, access-aware evaluation framework (OpenHalDet) standardizing instances into a shared semantic schema $s = (t, i, c, q, \omega, r^+, r^-)$ across black-box, gray-box, and white-box detectors. | ARC-Challenge, CommonsenseQA, TriviaQA, TruthfulQA, SQuAD v2, HotpotQA, CoQA, HaluEval-QA, RAGTruth, XSum, GSM8K, SVAMP, TheoremQA, HumanEval, MBPP, xLAM-Agent, Belebele | White-box probes (PRISM, MIND, SAPLMA) achieve >85% AUROC on SQuAD/TriviaQA under Llama-3.3-70B-Instruct; runtime profiling reveals multi-sample methods require >100 ms/ex compared to <1 ms/ex for white-box methods. | Full evaluation suite requires high GPU compute for hidden-state extractions and multi-sample generation across 17 datasets. |
| [2603.22812] | Adaptive Bayesian Estimation of Semantic Entropy using a hierarchical Bayesian framework, dynamic variance stopping thresholds, and guided semantic exploration via perturbation. | CoQA, TriviaQA, TruthfulQA, SimpleQA | Reduces sample budget by ~50% with a 12.6% average AUROC improvement; reaches 0.872 AUROC on TriviaQA (Mistral-Small-24B at $N=2$) vs. 0.703 for baseline $SE_{SDLG}$. | Restricted to zero-shot textual free-form question answering; not evaluated on multimodal or complex reasoning tasks. |
| [2607.10476] | Diversion Decoding actively challenges model candidate tokens during decoding, extracting structural feature representations fed into a lightweight machine-learning uncertainty assessor. | Modified Wikipedia Entity QA dataset (1,300 train / 3,600 test samples) | Achieves 74.66% AUROC on Llama 7B and 78.49% AUROC on Llama 13B (outperforming Semantic Entropy at 72.1%) with an expansion ratio of only 3.6. | Requires training an external machine-learning classifier; AUROC performance plateaus when the Maximum Generated Tokens Ratio (MGTR) exceeds 9. |
| [2407.04121] | RelD discriminator trained on the bilingual RelQA dataset, transforming multi-class feedback into binary reliability tags using machine, human, LLM, and composite metrics. | RelQA, SQuAD, DuReader, HotpotQA, MSMARCO, NewsQA, QUAC, CoQA, TriviaQA (web/wiki) | ELECTRA-backed RelD achieves top average scores of 0.888 on GPT-3.5 and 0.841 on LLaMA, outperforming BERT, RoBERTa, and DeBERTa backbones. | Performance degrades on complex/ambiguous contexts and specific domain categories (e.g., country-related queries vs. story-related queries). |
| [2512.22416] | Hughes Hallucination Evaluation Model (HHEM) combined with non-fabrication checking and segment-based retrieval as a lightweight classification pipeline. | HaluEval QA dataset, HaluEval Summarization dataset | HHEM + Non-Fabrication Checking achieves 82.20% accuracy and 78.90% TPR on QA in 1 hour (vs. 11 hours for multi-stage KnowHalu replication). | Performance drops significantly on long-context summarization tasks (55.80% accuracy) due to localized hallucinations. |

---

## Datasets & Benchmarks

Hallucination detection research relies on diverse task configurations to test generalization across different generation boundaries:

* **Free-Form & Open-Domain Question Answering:** Datasets such as TriviaQA, TruthfulQA, SimpleQA, and CoQA assess basic factual retrieval and common sense knowledge [2603.22812, 2606.06959, 2407.04121]. SimpleQA and TruthfulQA specifically target model overconfidence and truthfulness under deceptive prompts [2603.22812, 2606.06959].
* **Reading Comprehension & Dialogue QA:** SQuAD v2, HotpotQA (multi-hop reasoning), DuReader, MSMARCO, NewsQA, and QUAC test grounded context extraction [2407.04121, 2606.06959].
* **Retrieval-Augmented & Context-Grounded Generation:** HaluEval-QA and RAGTruth specifically evaluate hallucinations when an explicit reference passage is provided to the generator [2606.06959, 2512.22416].
* **Abstractive Summarization:** XSum and HaluEval Summarization measure unfaithfulness in long-form generation, where models tend to fabricate details not present in the source article [2606.06959, 2512.22416].
* **Reasoning, Code, and Tool Use:** Recent benchmark expansions in OpenHalDet evaluate complex reasoning (GSM8K, SVAMP, TheoremQA), code synthesis (HumanEval, MBPP), agentic tool invocation (xLAM-Agent), and cross-lingual understanding (Belebele) [2606.06959].
* **Entity-Level Annotations & RelQA:** RelQA provides multi-metric Dialogue format dataset instances ($D_i = \{c_i, q_i, a_i\}$ or $\{h_i, q_i, a_i\}$) combining machine metrics (ROUGE, BLEU, BERTScore), human annotations, and LLM-judge assessments into composite reliability labels [2407.04121]. Similarly, entity-focused Wikipedia datasets evaluate precise named-entity factual stability [2607.10476].

### Unified Standardization Frameworks
Prior benchmarks (e.g., HaluEval, RAGTruth, HalluMix) suffered from fragmented pipelines and limited domain coverage [2606.06959]. OpenHalDet unifies these benchmarks by standardizing prompt construction, truthfulness annotation via LLM-judges, detector scoring, and metric evaluation across black-box, gray-box, and white-box regimes under a shared schema $s = (t, i, c, q, \omega, r^+, r^-)$ [2606.06959].

---

## Agreements and Conflicting Findings

### Key Agreements Across Literature
1. **Inefficacy of Unassisted Verbalized Confidence:** Across multiple studies, prompting LLMs to state their own confidence (Verbalized Confidence) consistently performs poorly compared to structural or sampling detectors, averaging only 57.99%–61.94% AUROC across standard Llama and Qwen models [2606.06959].
2. **Computational Redundancy in Fixed Multi-Sample Sampling:** Exhaustive multi-sample approaches (e.g., standard Semantic Entropy or SelfCheckGPT with $N=10$) spend uniform compute across easy and hard queries. Studies agree that simple queries resolve semantic certainty rapidly, making fixed high-budget sampling computationally wasteful [2603.22812, 2607.10476, 2606.06959].
3. **Scaling Benefits Model Internal Detectors:** Larger model backbones enhance internal feature predictability. White-box state probes (e.g., PRISM, MIND, SAPLMA) show pronounced AUROC improvements when transitioning from 3B/8B models to larger 70B parameter models (e.g., achieving >85% AUROC on TriviaQA and SQuAD with Llama-3.3-70B) [2606.06959].
4. **Task Complexity & Summarization Bottlenecks:** Hallucination detection in long-context tasks (such as XSum or HaluEval Summarization) is systematically harder than in short-form QA. Lightweight discriminators drop from 82.20% accuracy on QA down to 55.80% on summarization [2512.22416], a trend mirrored in benchmark-wide evaluations [2606.06959].

### Conflicting Findings & Controversies
1. **White-Box Internal Probes vs. Gray-Box Likelihoods Across Diverse Scenarios:** 
   * *Pro-White-Box View:* Internal hidden-state probing methods (SAPLMA, MIND, PRISM) yield state-of-the-art performance on standard open-domain QA and reading comprehension tasks, significantly outperforming black-box and gray-box metrics [2606.06959].
   * *Counter-Evidence:* When evaluated across non-QA domains such as code generation (HumanEval, MBPP) or mathematical reasoning (GSM8K), white-box probes degrade substantially (e.g., MIND drops to ~54%–67% AUROC), whereas simple gray-box perplexity or sample-consistency baselines equal or surpass them [2606.06959].
2. **Deterministic Active Perturbation vs. Stochastic Semantic Entropy:**
   * *Diversion Decoding Perspective:* Diversion Decoding [2607.10476] posits that active decoding-time perturbation is superior to stochastic semantic entropy because it is fully deterministic, requires fewer generated responses ($\sim 2$ vs. $\sim 10$), and achieves higher AUROC (78.49% vs 72.1% on Llama 13B).
   * *Adaptive Bayesian Perspective:* Adaptive Bayesian Estimation [2603.22812] demonstrates that stochastic semantic sampling remains superior (reaching up to 0.913 AUROC on TriviaQA) if guided by dynamic variance thresholds and adaptive priors, eliminating the need to train specialized auxiliary machine-learning classifiers required by Diversion Decoding.

---

## Open Challenges

1. **Task and Scenario Generalization:** The majority of hallucination detectors are optimized for factual entity verification or short-answer QA. Performance degrades sharply when applied to chain-of-thought mathematical reasoning, multi-turn agent tool invocation, or abstractive code synthesis [2606.06959]. Developing detectors that generalize across disparate task structures without retraining remains an unsolved challenge.
2. **Localized Hallucination Detection in Long Contexts:** In summarization and long-form document RAG, hallucinations are frequently fine-grained or localized within large blocks of correct text. Lightweight classification models (e.g., HHEM) struggle to identify localized factual deviations, leading to high false-negative rates in summarization tasks [2512.22416].
3. **Trade-off Between Computational Latency and Detection Accuracy:** High-accuracy semantic entropy methods require generating and clustering multiple stochastic outputs, taking over $100\times$ longer in inference time ($103.96\text{ ms/ex}$ with 5 extra calls) compared to single-pass perplexity ($0.06\text{ ms/ex}$) [2606.06959]. While adaptive sampling [2603.22812] and diversion decoding [2607.10476] mitigate this cost, real-time deployment for low-latency applications remains difficult.
4. **Black-Box API Constraints:** Advanced white-box detection methods rely heavily on extracting internal hidden states across transformer layers or accessing exact token log-probabilities [2606.06959]. Because modern commercial LLMs are predominantly served as black-box APIs without logit or state access, state-of-the-art white-box detectors cannot be deployed on closed-source model outputs.
5. **Domain Sensitivity and Input Ambiguity:** Discriminator-based detectors (e.g., RelD) exhibit high variance in accuracy depending on topic domain and query ambiguity (e.g., experiencing higher classification error on entity geographical queries compared to narrative texts) [2407.04121]. Addressing ambiguity and context sensitivity without manual metric composition is an ongoing area of research.

## References
- [2606.06959] Xinyi Li, Zhen Fang, Yongxin Deng et al. (2026). *OpenHalDet: A Unified Benchmark for Hallucination Detection across Diverse Generation Scenarios*. arXiv:2606.06959.
- [2603.22812] Qiyao Sun, Xingming Li, Xixiang He et al. (2026). *Efficient Hallucination Detection: Adaptive Bayesian Estimation of Semantic Entropy with Guided Semantic Exploration*. arXiv:2603.22812.
- [2607.10476] Basel Abdeen, S M Tahmid Siddiqui, Meah Tahmeed Ahmed et al. (2026). *Hallucination Detection in Large Language Models Using Diversion Decoding*. arXiv:2607.10476.
- [2407.04121] Yuyan Chen, Qiang Fu, Yichen Yuan et al. (2024). *Hallucination Detection: Robustly Discerning Reliable Answers in Large Language Models*. arXiv:2407.04121.
- [2512.22416] Chenggong Zhang, Haopeng Wang, Hexi Meng (2025). *Hallucination Detection and Evaluation of Large Language Model*. arXiv:2512.22416.
