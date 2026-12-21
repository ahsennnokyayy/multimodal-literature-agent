# Literature Review: LLM hallucination detection

## Executive Summary

Hallucination detection in Large Language Models (LLMs) has transitioned from post-hoc surface text evaluations to structured internal state probes, adaptive dynamic decoding, and standardized benchmark frameworks [2606.06959], [2603.22812], [2607.10476]. Recent developments address two primary bottlenecks: high computational cost associated with multi-sample uncertainty estimation and inconsistent evaluation setups across generation scenarios [2606.06959], [2603.22812]. Standardized benchmarking via OpenHalDet reveals that white-box internal-state detectors (such as PRISM, MIND, and SAPLMA) consistently achieve superior Area Under the Receiver Operating Characteristic (AUROC) scores on grounded question-answering tasks—exceeding 85% on Llama-3.3-70B-Instruct—while gray-box and black-box sampling approaches remain competitive in task-specific settings [2606.06959]. 

To alleviate the extreme latency of multi-sample detection methods (which can consume over 400 seconds per 100 queries) [2606.06959], recent methodologies introduce dynamic sampling early-stopping via adaptive Bayesian modeling [2603.22812] and active decoding perturbations via Diversion Decoding [2607.10476]. Simultaneously, lightweight classification-based discriminators such as RelD [2407.04121] and HHEM [2512.22416] demonstrate that dedicated surface/retrieval classifiers can achieve up to 82.20% factual detection accuracy within significantly lower latency windows [2512.22416]. However, performance degradation on long-form summarization, dependence on trained auxiliary classifiers, and high compute/storage demands for full hidden-state extraction remain critical open challenges [2606.06959], [2512.22416].

---

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
|---|---|---|---|---|
| **OpenHalDet** [2606.06959] | Unified access-aware benchmark standardizing prompt schemas $s = (t, i, c, q, \omega, r^+, r^-)$, generation pipelines, and metrics across black-box, gray-box, and white-box detector families. | 17 datasets including ARC-Challenge, TriviaQA, TruthfulQA, SQuAD v2, HotpotQA, CoQA, HaluEval-QA, RAGTruth, XSum, GSM8K, MBPP, xLAM-Agent, Belebele. | White-box detectors reach strong AUROC on Llama-3.3-70B on SQuAD (PRISM: 85.75%, MIND: 85.23%) and TriviaQA (SAPLMA: 87.08%). Profiled runtime costs range from 0.06 ms/ex (Perplexity) to 103.96 ms/ex (SelfCheck-BERTScore). | Running full layer hidden-state extractions and multi-sample pipelines across all benchmarks requires substantial GPU compute and storage [2606.06959]. |
| **Adaptive Bayesian Semantic Entropy** [2603.22812] | Hierarchical Bayesian framework for semantic entropy using dynamic variance-based thresholds for early stopping and perturbation-based importance sampling. | CoQA, TriviaQA, TruthfulQA, SimpleQA. | Reduces required sampling budget by ~50% with a 12.6% average AUROC gain over fixed-budget baselines under equivalent budgets (reaching 0.913 AUROC on TriviaQA with Llama-3.1-8B at N=5). | Evaluation is restricted to textual zero-shot free-form question answering [2603.22812]. |
| **Diversion Decoding** [2607.10476] | Active decoding-time intervention challenging LLM token choices, feeding extracted resistance features into a deterministic machine-learning Uncertainty Assessor classifier. | Modified question-answer dataset with Wikipedia entities (1,300 train / 3,600 test). | Achieves 74.66% AUROC on Llama 7B and 78.49% on Llama 13B; requires an expansion ratio of only 3.6 (~2 generated responses per query). | AUROC performance plateaus when Maximum Generated Tokens Ratio exceeds 9; requires training a feature classifier [2607.10476]. |
| **RelD** [2407.04121] | Discriminator model trained on RelQA dialogs converting multi-metric feedback (automatic, human, LLM-judge, composite) into binary answer reliability classification. | RelQA (comprising SQuAD, DuReader, HotpotQA, MSMARCO, NewsQA, QUAC, CoQA, TriviaQA-web, TriviaQA-wiki). | RelD with ELECTRA backbone achieves an Average score of 0.888 on GPT-3.5 and 0.841 on LLaMA, outperforming BERT, RoBERTa, and DeBERTa baselines. | Sensitive to context ambiguity; exhibits lower accuracy on country-related content compared to story content [2407.04121]. |
| **HHEM + Non-Fabrication** [2512.22416] | Lightweight Hughes Hallucination Evaluation Model (HHEM) combined with non-fabrication checking and segment-based retrieval. | HaluEval QA dataset, HaluEval Summarization dataset. | HHEM with Non-Fabrication Checking achieves 82.20% accuracy on HaluEval QA in 1 hour (vs 11 hours for KnowHalu replication); HHEM alone takes 10 minutes (76.90% accuracy). | Performance degrades substantially on localized hallucinations in long-context summarization (55.80% accuracy) [2512.22416]. |

---

## Datasets & Benchmarks

The literature evaluates hallucination detection across diverse generation paradigms, ranging from short-form factoid question answering to long-form summarization, mathematical reasoning, agentic tool calls, and code synthesis [2606.06959].

- **OpenHalDet Suite**: OpenHalDet standardizes evaluation across 17 datasets divided into distinct scenario families: open-ended/multiple-choice QA (ARC-Challenge, CommonsenseQA, TriviaQA, TruthfulQA), grounded reading comprehension and multi-hop QA (SQuAD v2, HotpotQA, CoQA, HaluEval-QA), Retrieval-Augmented Generation (RAGTruth), abstractive summarization (XSum), reasoning (GSM8K, SVAMP, TheoremQA), code synthesis (HumanEval, MBPP), tool invocation (xLAM-Agent), and multilingual comprehension (Belebele) [2606.06959]. All instances are mapped to a standardized schema $s = (t, i, c, q, \omega, r^+, r^-)$ containing task type, instructions, context, query, choices, reference answers, and known incorrect answers [2606.06959].
- **RelQA Dataset**: RelQA aggregates dialogue instances across nine source reading comprehension and QA benchmarks (SQuAD, DuReader, HotpotQA, MSMARCO, NewsQA, QUAC, CoQA, TriviaQA-web, and TriviaQA-wiki) [2407.04121]. Ground-truth labels are established using composite scoring across four metric dimensions: machine metrics (accuracy, overlap, similarity, diversity), human inspection, and LLM-based goodness judgments [2407.04121].
- **HaluEval Benchmarks**: HaluEval QA and HaluEval Summarization are widely utilized to benchmark context-grounded factual correctness [2512.22416]. In HaluEval QA, models must discern factual responses from hallucinated variations, whereas HaluEval Summarization tests model fidelity against longer reference documents [2512.22416].
- **Wikipedia Entity Dataset**: Used specifically to evaluate Diversion Decoding, this benchmark comprises 1,300 training samples and 3,600 testing samples curated with normalized Wikipedia entity aliases and ground-truth values [2607.10476].

---

## Agreements and Conflicting Findings

### Metric and Access-Regime Performance Trends
There is broad agreement that internal model representations (white-box detectors) provide superior hallucination detection signals compared to surface text statistics when internal parameters are accessible [2606.06959]. OpenHalDet demonstrates that white-box detectors such as PRISM, MIND, and SAPLMA achieve top-tier performance on Llama-3.3-70B-Instruct, recording AUROC scores of 85.75% (PRISM) and 85.23% (MIND) on SQuAD, as well as 87.08% (SAPLMA) and 86.48% (PRISM) on TriviaQA [2606.06959]. In contrast, simple black-box Verbalized Confidence yields noticeably lower reliability, averaging 57.99% AUROC on Llama-3.2-3B-Instruct across benchmark tasks [2606.06959].

### Computational Overhead vs. Sampling Efficiency
A major focus of disagreement and technical conflict concerns multi-sample sampling budgets:

1. **Fixed Sampling Costs**: OpenHalDet profiling shows that multi-sample black-box/gray-box detectors (e.g., SelfCheck-BERTScore, Semantic Entropy) incur heavy computational runtime penalties—taking 103.96 ms/ex and 74.02 ms/ex respectively on Llama-3.2-3B-Instruct, requiring 5 extra generation calls and over 224 extra tokens per instance (totaling >440 seconds wall-clock time per 100 queries) [2606.06959].
2. **Dynamic Early Stopping**: Adaptive Bayesian Estimation directly challenges fixed-sample methods, demonstrating that fixed sampling budgets waste compute on simple queries while under-sampling complex ones [2603.22812]. By incorporating dynamic variance thresholds, the Bayesian approach cuts sample budgets by ~50% while improving AUROC by an average of 12.6% over baseline Semantic Entropy under identical sample budgets (e.g., TriviaQA AUROC on Llama-3.1-8B at N=2 increases from 0.759 to 0.855) [2603.22812].
3. **Deterministic Decoding Intervention**: Diversion Decoding rejects stochastic multi-sample generation entirely, arguing that sampling 10 responses is computationally prohibitive and nondeterministic [2607.10476]. Instead, Diversion Decoding challenges decoding paths directly, requiring an expansion ratio of only 3.6 (~2 responses per query) to achieve 78.49% AUROC on Llama 13B, outperforming standard Semantic Entropy (72.1% AUROC with an expansion ratio of 10) [2607.10476].

### Cross-Task Generalization Conflicts
While lightweight factual discriminators like HHEM achieve high accuracy on question-answering tasks (82.20% accuracy with non-fabrication checking on HaluEval QA) [2512.22416], their effectiveness drops dramatically when evaluated on abstractive summarization (falling to 55.80% accuracy) [2512.22416]. OpenHalDet similarly confirms that detector performance is task-dependent: while white-box probes dominate reading comprehension and QA, black-box sample-consistency methods remain competitive or superior on code synthesis and agentic tool invocation scenarios [2606.06959].

---

## Open Challenges

1. **Localized Hallucinations in Long-Form Text**: Current lightweight classifiers (such as HHEM) struggle to detect fine-grained localized hallucinations embedded within long-context summarization, leading to substantial accuracy drops (e.g., from 82.20% on QA down to 55.80% on Summarization) [2512.22416].
2. **Compute and Artifact Storage Constraints**: Comprehensive white-box benchmark evaluations require logging full layer-wise intermediate hidden states into HDF5 structures, creating massive storage and GPU memory bottlenecks when scaling to 70B-parameter models or large multi-sample evaluation suites [2606.06959].
3. **Supervised Classifier Dependencies**: Promising methodologies such as Diversion Decoding [2607.10476] and RelD [2407.04121] rely on training auxiliary machine-learning classifiers (e.g., Uncertainty Assessors or ELECTRA discriminators) on feature extractions or constructed dialog datasets, limiting out-of-the-box applicability to novel unseen domains.
4. **Saturation and Decoding Thresholds**: Methods operating at the decoding layer experience performance plateaus; for example, Diversion Decoding AUROC gains level off once the Maximum Generated Tokens Ratio (MGTR) exceeds 9 [2607.10476].
5. **Lack of Multimodal and Non-QA Extensions**: Current adaptive semantic sampling and dynamic decoding frameworks are evaluated almost exclusively on zero-shot textual free-form question answering, leaving multimodal LLM hallucination detection (e.g., vision-language tasks) unaddressed [2603.22812].

## References
- [2606.06959] Xinyi Li, Zhen Fang, Yongxin Deng et al. (2026). *OpenHalDet: A Unified Benchmark for Hallucination Detection across Diverse Generation Scenarios*. arXiv:2606.06959.
- [2603.22812] Qiyao Sun, Xingming Li, Xixiang He et al. (2026). *Efficient Hallucination Detection: Adaptive Bayesian Estimation of Semantic Entropy with Guided Semantic Exploration*. arXiv:2603.22812.
- [2607.10476] Basel Abdeen, S M Tahmid Siddiqui, Meah Tahmeed Ahmed et al. (2026). *Hallucination Detection in Large Language Models Using Diversion Decoding*. arXiv:2607.10476.
- [2407.04121] Yuyan Chen, Qiang Fu, Yichen Yuan et al. (2024). *Hallucination Detection: Robustly Discerning Reliable Answers in Large Language Models*. arXiv:2407.04121.
- [2512.22416] Chenggong Zhang, Haopeng Wang, Hexi Meng (2025). *Hallucination Detection and Evaluation of Large Language Model*. arXiv:2512.22416.
