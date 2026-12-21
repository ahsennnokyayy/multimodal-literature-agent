# Literature Review: LLM hallucination detection

## Executive Summary

Hallucination detection in Large Language Models (LLMs) has evolved from basic multi-sample consistency metrics to dynamic sampling, active decoding perturbations, internal state probing, and lightweight classification models. Standardizing detector evaluation across generation paradigms is addressed by OpenHalDet, which provides a unified benchmark spanning black-box, gray-box, and white-box detectors across 17 task scenarios [2606.06959]. To tackle the high computational burden of multi-sample detection methods, adaptive Bayesian estimation introduces dynamic variance thresholds for early stopping, cutting sampling requirements while improving detection metrics [2603.22812]. Alternatively, Diversion Decoding actively challenges model responses during decoding to extract uncertainty features with minimal sample generation overhead [2607.10476]. For discriminator-based detection, the RelD framework fine-tunes an ELECTRA encoder on a bilingual dialogue dataset (RelQA) to evaluate factual answer reliability [2407.04121]. Finally, lightweight models such as the Hughes Hallucination Evaluation Model (HHEM) demonstrate that classification-based post-hoc evaluation can significantly reduce judging time compared to multi-stage pipelines like KnowHalu [2512.22416].

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
| --- | --- | --- | --- | --- |
| [2606.06959] | OpenHalDet: unified benchmark standardizing black-box, gray-box, and white-box detectors via a shared semantic instance schema | ARC-Challenge, CommonsenseQA, TriviaQA, TruthfulQA, SQuAD v2, HotpotQA, CoQA, HaluEval-QA, RAGTruth, XSum, GSM8K, SVAMP, TheoremQA, HumanEval, MBPP, xLAM-Agent, Belebele | White-box detectors reach up to 87.08% AUROC on TriviaQA (Llama-3.3-70B); profiles trade-offs between Perplexity (0.06 ms/ex) and SelfCheck-BERTScore (103.96 ms/ex) | Requires substantial GPU compute resources for multi-sample or hidden-state extraction paradigms [2606.06959]. |
| [2603.22812] | Adaptive Bayesian Estimation of Semantic Entropy using dynamic variance thresholds for early stopping and guided semantic exploration | CoQA, TriviaQA, TruthfulQA, SimpleQA | Requires ~50% fewer samples while achieving up to 16.9% AUROC improvement over SE_SDLG on TriviaQA (Mistral-Small-24B, N=2) | Evaluation is restricted to textual zero-shot free-form question answering datasets [2603.22812]. |
| [2607.10476] | Diversion Decoding: actively challenges responses during decoding to extract model resistance features for an uncertainty classifier | Modified Wikipedia entity QA dataset (1,300 train / 3,600 test) | Achieves 78.49% AUROC on Llama 13B with an expansion ratio of 3.6 (~2 responses per query) | Performance plateaus when Maximum Generated Tokens Ratio exceeds 9; requires training a feature classifier [2607.10476]. |
| [2407.04121] | RelD discriminator trained on RelQA to map multi-class answer reliability into binary classification across automatic, human, and composite metrics | RelQA, SQuAD, DuReader, HotpotQA, MSMARCO, NewsQA, QUAC, CoQA, TriviaQA-web, TriviaQA-wiki | ELECTRA-backed RelD achieves an average score of 0.888 on GPT-3.5 and 0.841 on LLaMA | Sensitive to input context ambiguity; shows reduced performance on country-related content compared to story-related content [2407.04121]. |
| [2512.22416] | Hughes Hallucination Evaluation Model (HHEM): lightweight classification model enhanced with non-fabrication checking and segment retrieval | HaluEval QA dataset, HaluEval Summarization dataset | Cuts QA evaluation time to 10 minutes (vs 11 hours for KnowHalu replication), reaching 82.20% accuracy with non-fabrication checking | Struggles with localized hallucinations in long-context summarization; test set size was constrained due to compute [2512.22416]. |

## Datasets & Benchmarks

The literature utilizes a wide range of benchmarks spanning open-ended question answering, task-oriented generation, and synthetic hallucination datasets:

- **Open-Ended & Reading Comprehension QA:** TriviaQA is used extensively across multiple studies [2606.06959, 2603.22812, 2407.04121], as are CoQA [2606.06959, 2603.22812, 2407.04121], SQuAD / SQuAD v2 [2606.06959, 2407.04121], HotpotQA [2606.06959, 2407.04121], and TruthfulQA [2606.06959, 2603.22812]. Specialized QA sets include SimpleQA [2603.22812], HaluEval QA / HaluEval-QA [2606.06959, 2512.22416], and a modified Wikipedia entity dataset [2607.10476].
- **Bilingual & Multi-Source Dialogue QA:** RelQA aggregates diverse context-question-answer configurations across SQuAD, DuReader, HotpotQA, MSMARCO, NewsQA, QUAC, CoQA, TriviaQA-web, and TriviaQA-wiki to train and evaluate answer reliability discriminators [2407.04121].
- **Task-Specific & Multi-Scenario Benchmarks:** OpenHalDet introduces multi-scenario coverage incorporating multiple-choice QA (ARC-Challenge, CommonsenseQA), Retrieval-Augmented Generation (RAGTruth), Abstractive Summarization (XSum), Math reasoning (GSM8K, SVAMP), Scientific reasoning (TheoremQA), Code generation (HumanEval, MBPP), Agentic tool-use (xLAM-Agent), and Multilingual QA (Belebele) [2606.06959]. Summarization hallucinations are independently targeted using the HaluEval Summarization dataset [2512.22416].
- **Unified Schemas:** To address prompt and pipeline inconsistencies across these benchmarks, OpenHalDet unifies instances into a role-decomposed schema $s = (t, i, c, q, \omega, r^+, r^-)$ to standardise prompt formatting, generation, and annotation [2606.06959].

## Agreements and Conflicting Findings

### Agreements on High Costs of Sampling-Based Detection
There is broad consensus across multiple studies that traditional multi-sample hallucination detectors—such as baseline Semantic Entropy or SelfCheckGPT—incur high computational and latency costs [2606.06959, 2603.22812, 2607.10476, 2512.22416]. Empirical profiling shows that SelfCheck-BERTScore requires 103.96 ms/example with 5.0 extra generation calls and 224.3 extra tokens per example, compared to single-pass methods like Perplexity which require 0.06 ms/example [2606.06959]. To address this waste, Adaptive Bayesian Estimation reduces the sample budget by ~50% via dynamic early stopping thresholds [2603.22812], Diversion Decoding operates with an expansion ratio of 3.6 (~2 responses per query) compared to 10 for standard semantic entropy [2607.10476], and HHEM reduces judging execution time from 11 hours (KnowHalu replication) to 10 minutes on QA data [2512.22416].

### Agreements on Task Complexity Impact
Studies consistently find that hallucination detection performance drops on complex, long-context, or non-QA generation tasks [2606.06959, 2512.22416]. For instance, HHEM achieves 82.20% accuracy on HaluEval QA (with non-fabrication checking), but accuracy drops to 55.80% on HaluEval Summarization [2512.22416]. Similarly, OpenHalDet reports lower scenario-level black-box AUROC averages on Llama-3.1-8B for Summarization (59.64%) and Multilingual QA (64.19%) compared to standard QA (70.19%) [2606.06959].

### Conflicting Findings: Relative Superiority of Detection Paradigms
The literature reveals explicit conflicts regarding the performance ranking of uncertainty estimation techniques:

1. **Semantic Entropy vs. Likelihood/Lexical Baselines:**
   - In a specialized Wikipedia entity QA setup, Diversion Decoding reports that Semantic Entropy (71.9% on Llama 7B, 72.1% on Llama 13B) outperforms predictive entropy (67.0% / 70.1%) and lexical similarity (64.4% / 61.7%) [2607.10476].
   - Conversely, in the standardized OpenHalDet profiling on Llama-3.2-3B across ARC-Challenge, CoQA, GSM8K, and MBPP, standard Semantic Entropy achieves an aggregate AUROC of 64.4%, whereas likelihood-based SAR achieves 84.8% and simple Perplexity achieves 77.3% [2606.06959].
   - *Explaining the Conflict:* This variance stems from dataset domain differences (entity-specific QA vs. multi-scenario benchmarks) and sampling parameters. Adaptive Bayesian analysis demonstrates that Semantic Entropy performance fluctuates substantially based on the sample count budget ($N=2$ vs $N=5$) and whether adaptive prior estimations are applied (e.g., Llama-3.1-8B TriviaQA AUROC increases from 0.759 to 0.866 when increasing fixed samples from $N=2$ to $N=5$) [2603.22812].

2. **Black-Box vs. Internal White-Box Probing:**
   - On smaller model backbones (e.g., Llama-3.2-3B), black-box sample-consistency methods like SelfCheckGPT-BERTScore (79.2% AUROC) outperform supervised internal state probes like SAPLMA (58.3% AUROC) or ICR Probe (53.2% AUROC) [2606.06959].
   - However, when scaled to larger models (Llama-3.3-70B-Instruct), white-box detectors significantly surpass black-box methods, with SAPLMA achieving 87.08% on TriviaQA and MIND achieving 85.23% on SQuAD, whereas black-box family averages remain at 75.46% and 63.76% respectively [2606.06959].
   - *Explaining the Conflict:* Internal representation probes rely on rich layer hidden-state representations that emerge more distinctly in larger parameter models (70B) compared to smaller instruction-tuned models (3B) [2606.06959].

## Open Challenges

- **Localized Hallucination Detection in Long Contexts:** Methods struggle to isolate fine-grained, localized factual errors within long-context generation tasks such as abstractive summarization, leading to lower detection accuracy compared to short-form QA [2512.22416].
- **Sensitivity to Context Domain and Topic Ambiguity:** Discriminator models like RelD exhibit degraded performance when handling ambiguous input queries or specific domain topics (e.g., classifying country-related facts proves more difficult than story-related content) [2407.04121].
- **High Computational and Memory Bottlenecks:** Evaluating multi-sample consistency or extracting full hidden-state representations across all network layers demands massive GPU resources, creating constraints that force researchers to truncate evaluation set sizes [2606.06959, 2512.22416].
- **Domain Generalization Beyond Zero-Shot QA:** Efficient uncertainty estimators (such as adaptive Bayesian semantic entropy) are primarily tailored for zero-shot text QA and require further adaptation for multimodal tasks or long-form reasoning pipelines [2603.22812].
- **Classifier Training Overhead and Decoding Constraints:** Active perturbation techniques like Diversion Decoding require training secondary machine-learning classifiers on extracted features, and their detection performance plateaus when the Maximum Generated Tokens Ratio exceeds specific thresholds [2607.10476].

## References
- [2606.06959] Xinyi Li, Zhen Fang, Yongxin Deng et al. (2026). *OpenHalDet: A Unified Benchmark for Hallucination Detection across Diverse Generation Scenarios*. arXiv:2606.06959.
- [2603.22812] Qiyao Sun, Xingming Li, Xixiang He et al. (2026). *Efficient Hallucination Detection: Adaptive Bayesian Estimation of Semantic Entropy with Guided Semantic Exploration*. arXiv:2603.22812.
- [2607.10476] Basel Abdeen, S M Tahmid Siddiqui, Meah Tahmeed Ahmed et al. (2026). *Hallucination Detection in Large Language Models Using Diversion Decoding*. arXiv:2607.10476.
- [2407.04121] Yuyan Chen, Qiang Fu, Yichen Yuan et al. (2024). *Hallucination Detection: Robustly Discerning Reliable Answers in Large Language Models*. arXiv:2407.04121.
- [2512.22416] Chenggong Zhang, Haopeng Wang, Hexi Meng (2025). *Hallucination Detection and Evaluation of Large Language Model*. arXiv:2512.22416.
