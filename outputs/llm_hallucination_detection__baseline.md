# Literature Review: LLM hallucination detection

## Executive Summary

Hallucination in Large Language Models (LLMs)—where models generate outputs that are fluent yet factually inaccurate or ungrounded—presents a major safety risk in real-world deployments [2606.06959, 2603.22812]. To mitigate this issue, recent research has focused on hallucination detection, developing techniques that fall broadly into uncertainty estimation, decoding perturbation, discriminative classification, and standardized evaluation frameworks.

Recent literature highlights three major shifts in detection paradigms:
1. **Computational Efficiency**: Transitioning from expensive fixed-budget sampling and heavy multi-stage LLM verification to dynamic sampling budgets [2603.22812], single-pass or two-pass decoding steerings [2607.10476], and dedicated lightweight classifiers [2512.22416].
2. **Access-Aware Methodologies**: Categorizing detectors based on visibility into the generation process—black-box (token outputs/consistency), gray-box (probabilities/logits), and white-box (hidden states/attention maps) [2606.06959].
3. **Standardization and Benchmark Rigor**: Addressing evaluation inconsistencies caused by varying decoding strategies, prompts, and backbones through unified benchmarks [2606.06959].

---

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
| :--- | :--- | :--- | :--- | :--- |
| **OpenHalDet** [2606.06959] | Unified standardized benchmark pipeline covering black-box, gray-box, and white-box detectors. | Heterogeneous QA and generation tasks across diverse domains and contexts. | Standardizes prompt construction, scoring, and evaluation metrics across heterogeneous detectors. | Focuses on benchmark standardization rather than proposing a standalone detector model. |
| **Sun et al.** [2603.22812] | Adaptive Bayesian estimation of semantic entropy using dynamic variance thresholds and guided semantic exploration. | 4 Question Answering (QA) datasets. | ~50% sample reduction in low budgets; +12.6% average AUROC improvement under equal budgets. | Requires iterative dynamic sampling and hierarchical Bayesian uncertainty modeling. |
| **Abdeen et al.** [2607.10476] | Diversion Decoding: actively steering decoding away from top token paths to measure resistance and estimate confidence. | Question Answering datasets. | Outperforms multi-sample probabilistic baselines requiring only 2 generated responses. | Requires internal access to decoding probabilities/logits and secondary classifier training. |
| **Chen et al.** [2407.04121] | RelD: Supervised discriminator model trained on a bilingual dialogue dataset (RelQA) using composite metrics. | RelQA (bilingual QA dataset) and out-of-distribution QA datasets. | Robust detection across diverse LLM backbones for both in-distribution and OOD evaluation settings. | Depends on curated supervised training data and metric computation overhead. |
| **Zhang et al.** [2512.22416] | Lightweight classification (HHEM) combined with non-fabrication checking and segment-based retrieval. | QA and Summarization tasks. | Reduces evaluation time from 8 hours (KnowHalu) to 10 minutes; 82.2% accuracy and 78.9% TPR. | Global classification struggles with localized factual errors in long texts without segment retrieval. |

---

## Datasets & Benchmarks

Evaluating hallucination detectors requires structured datasets across diverse domain settings:

- **OpenHalDet Benchmark** [2606.06959]: Introduced as a unified evaluation pipeline to rectify inconsistent inference configurations (e.g., mismatched decoding parameters, prompts, or model backbones). It spans diverse task formats, answer lengths, and model access levels (black-box, gray-box, white-box), establishing standardized protocols for detector comparison.
- **RelQA** [2407.04121]: A bilingual (English/Chinese) question-answering dialogue dataset specifically constructed to train and evaluate hallucination discriminators (e.g., RelD) across both in-distribution and out-of-distribution generation settings.
- **Task-Specific Benchmarks**: Question-answering (QA) and summarization benchmarks remain the standard testbed for semantic entropy [2603.22812], diversion decoding [2607.10476], and factual consistency classifiers like HHEM [2512.22416]. Summarization datasets in particular highlight specialized challenges, such as localized or fine-grained span errors [2512.22416].

---

## Agreements and Conflicting Findings

### Agreements
- **High Latency of LLM-as-a-Judge**: Multi-stage LLM verification frameworks (e.g., KnowHalu) suffer from high inference latency and computational overhead. Replacing or augmenting these with lightweight classifiers [2512.22416] or dynamic sampling schemes [2603.22812] dramatically accelerates evaluation.
- **Consistency Correlates with Confidence**: Semantically consistent generations across different decoding paths strong indicate model correctness, whereas high variance signals internal uncertainty and potential hallucination [2603.22812, 2607.10476].
- **Impact of Model Scale**: Parameter scale significantly influences factual accuracy; larger models (e.g., 7B–9B parameters) generally exhibit fewer hallucinations than smaller models [2512.22416].

### Conflicting Findings and Nuances
- **Multi-Sample Generation vs. Targeted Perturbation**: While dynamic semantic entropy methods rely on adaptive multi-sample generation [2603.22812], diversion decoding demonstrates that evaluating model "resistance" across just two steered responses achieves competitive performance at substantially lower computational cost [2607.10476].
- **Model Scale Stability**: Although hallucination rates decline in larger models overall, intermediate-sized models demonstrate non-linear instability in truthfulness, showing higher variance depending on task context [2512.22416].
- **Detector Generalizability**: Reported detector performance fluctuates heavily depending on prompt formats, decoding settings, and target model access (black-box vs. white-box) [2606.06959]. Supervised discriminators (e.g., RelD) achieve high accuracy on target benchmarks [2407.04121], but their cross-domain performance must be standardly measured under controlled inference protocols [2606.06959].

---

## Open Challenges

1. **Localized Hallucination Detection in Long Documents**: Global classification models (such as HHEM) achieve high throughput but frequently miss localized, fine-grained factual fabrications embedded in long-form outputs or summaries, requiring segment-level retrieval interventions [2512.22416].
2. **Unified Evaluation and Reproducibility**: Inconsistent decoding hyperparameter choices, varying prompt templates, and non-standard metric definitions across prior studies impede direct comparisons between black-box, gray-box, and white-box methods [2606.06959].
3. **Real-Time Efficiency vs. Detection Accuracy**: Balancing low-latency execution for interactive systems with thorough uncertainty quantification remains difficult; dynamic sampling [2603.22812] and decoding steering [2607.10476] reduce overhead, but high-stakes applications still demand guaranteed reliability without latency penalties.

## References
- [2606.06959] OpenHalDet: A Unified Benchmark for Hallucination Detection across Diverse Generation Scenarios (2026). arXiv:2606.06959.
- [2603.22812] Efficient Hallucination Detection: Adaptive Bayesian Estimation of Semantic Entropy with Guided Semantic Exploration (2026). arXiv:2603.22812.
- [2607.10476] Hallucination Detection in Large Language Models Using Diversion Decoding (2026). arXiv:2607.10476.
- [2407.04121] Hallucination Detection: Robustly Discerning Reliable Answers in Large Language Models (2024). arXiv:2407.04121.
- [2512.22416] Hallucination Detection and Evaluation of Large Language Model (2025). arXiv:2512.22416.
