# Literature Review: retrieval augmented generation evaluation

## Executive Summary

Evaluating Retrieval-Augmented Generation (RAG) architectures requires assessing multiple dimensions, including retrieval quality, component adaptability, LLM core capabilities, and domain-specific efficacy [2309.15217, 2504.17137, 2309.01431, 2505.04680, 2402.13178]. Frameworks such as Ragas introduce automated reference-free metrics to evaluate faithfulness, answer relevance, and context relevance without relying on human ground-truth annotations [2309.15217]. Benchmark suites like RGB and MIRAGE evaluate core system capabilities, quantifying performance under noise, negative rejection, information integration, counterfactual context, noise vulnerability, and context acceptability [2504.17137, 2309.01431]. Domain-specific evaluations in healthcare and medicine demonstrate that RAG pipelines systematically outperform non-RAG baselines and Chain-of-Thought (CoT) prompting, though performance remains sensitive to noise ratios, retriever selection, and document formatting [2505.04680, 2402.13178].

---

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
| --- | --- | --- | --- | --- |
| [2309.15217] | Automated reference-free evaluation using LLMs to compute metrics across Faithfulness, Answer Relevance, and Context Relevance | WikiEval | Pairwise accuracy agreement with human annotators: 0.95 (Faithfulness), 0.78 (Answer Relevance), 0.70 (Context Relevance) | Context relevance evaluation degrades on long contexts; agreement drops when candidate answer differences are subtle |
| [2504.17137] | Component-specific benchmark (MIRAGE) assessing RAG adaptability metrics (Noise Vulnerability, Context Acceptability, Insensitivity, Misinterpretation) using multi-layered filtering | MIRAGE (PopQA, IfQA, NQ, DROP, TriviaQA, Wikipedia Dump) | nv-embed-v2 top-1 F1 of 73.92; GPT-4o + nv-embed-v2 achieves top-1 Noise Vulnerability of 15.38 and Context Acceptability of 75.76 | Small proportion of false labels may persist; benchmark focuses on standard QA without complex adversarial examples |
| [2309.01431] | Capability-based benchmark (RGB) evaluating LLMs across 4 core testbeds: noise robustness, negative rejection, information integration, and counterfactual robustness | RGB (English and Chinese) | ChatGPT noise robustness accuracy drops from 96.33% (0 noise) to 76.00% (0.8 noise); Rej* max 45.00%; counterfactual accuracy drops from 89% to 9% | LLMs struggle with negative rejection, information integration, and counterfactual contexts; fail to follow explicit rejection instructions |
| [2505.04680] | Multifactorial design (720 experiments) comparing RAG retrieval pipelines (Vector, Full-text, Hybrid, SHy, ColBERTv2) against non-RAG baselines | RAGEv-Bench, PubMedQA, RP, VHT, AMR | RAG outperforms non-RAG baselines across all metrics; SHy pipeline achieves top average precision of 0.85 on PubMedQA | Demands significantly higher computational power than prompt engineering; requires further refinement for policy support tasks |
| [2402.13178] | MedRAG framework evaluating 41 combinations of corpora, retrievers, and LLMs using Question-Only Retrieval (QOR) across medical QA datasets | MMLU-Med, MedQA-US, MedMCQA, PubMedQA*, BioASQ-Y/N | MedRAG improves LLM accuracy by up to 18% over CoT; GPT-4 accuracy increases from 73.44% to 79.97% | Examination datasets lack ground-truth document labels; PMC full-text articles and FAQs excluded; cross-encoders not evaluated |

---

## Datasets & Benchmarks

Benchmark datasets for RAG evaluation span general open-domain question answering, diagnostic capability testbeds, and specialized medical literature [2309.15217, 2504.17137, 2309.01431, 2505.04680, 2402.13178].

- **WikiEval**: Used by Ragas to evaluate reference-free metric alignment against human annotators for faithfulness, answer relevance, and context relevance [2309.15217].
- **MIRAGE (General QA)**: A metric-intensive benchmark featuring 7,560 QA instances mapped to a 37,800-entry retrieval pool [2504.17137]. It is constructed via Elastic Search and multi-layered filtering (using Command-R, Llama-3.1, and Title Match) across PopQA, IfQA, NQ, DROP, TriviaQA, and a 6.8M document / 16.8M chunk Wikipedia Dump [2504.17137].
- **Retrieval-Augmented Generation Benchmark (RGB)**: A dual-language (English and Chinese) corpus divided into four core testbeds targeting noise robustness, negative rejection, information integration, and counterfactual robustness [2309.01431].
- **RAGEv-Bench & Healthcare Datasets**: A healthcare document benchmark framework evaluated on PubMedQA, RP, VHT, and AMR datasets across a 720-experiment multifactorial design [2505.04680].
- **MIRAGE (Medical QA)**: A medical RAG benchmark comprising 7,663 questions spanning five datasets: MMLU-Med (1,089 questions), MedQA-US (1,273 questions), MedMCQA (4,183 questions), PubMedQA* (500 questions), and BioASQ-Y/N (618 questions) [2402.13178]. Evaluation corpora include PubMed (23.9M docs), StatPearls (301.2k snippets), Textbooks (125.8k snippets), Wikipedia (29.9M snippets), and MedCorp (54.2M snippets) [2402.13178].

---

## Agreements and Conflicting Findings

### Points of Convergence
- **RAG Superiority over Non-RAG Baselines**: Integrating RAG systematically improves generation performance over baseline non-RAG models and Chain-of-Thought (CoT) prompting across general and specialized domains when relevant context is provided [2504.17137, 2505.04680, 2402.13178]. In medical QA, MedRAG boosts LLM accuracy by up to 18% over CoT, raising GPT-4 average accuracy from 73.44% to 79.97% and GPT-3.5 average accuracy from 60.69% to 71.57% [2402.13178]. On general QA, GPT-4o accuracy rises from a Base score of 45.82% without context to 87.49% in Mixed Context and 91.14% in Oracle Context [2504.17137].
- **Superiority of Hybrid Retrieval**: Hybrid retrieval strategies outperform single retrieval techniques [2505.04680, 2402.13178]. In healthcare documents, the SHy (Single Hybrid) pipeline achieves the top average precision of 0.85 on PubMedQA binary questions [2505.04680]. Similarly, Reciprocal Rank Fusion (RRF-2 and RRF-4) combining BM25 and dense retrievers achieves peak performance across medical corpora [2402.13178].

### Conflicting Findings & Opposing Vulnerabilities
- **Benchmark Nomenclature Overlap**: Two distinct papers introduce separate benchmarks under the identical name "MIRAGE" [2504.17137, 2402.13178]. One MIRAGE benchmark evaluates component-specific RAG adaptability metrics on general QA datasets [2504.17137], whereas the other MIRAGE benchmark evaluates medical QA across five clinical examination and literature datasets [2402.13178].
- **Context Augmentation vs. Noise Sensitivity**: While relevant context boosts accuracy [2504.17137, 2505.04680, 2402.13178], introducing noisy or counterfactual context severely degrades performance [2309.01431, 2504.17137]. On RGB, ChatGPT accuracy drops from 96.33% at 0 noise to 76.00% at a 0.8 noise ratio in English, and from 95.67% to 70.67% in Chinese [2309.01431]. When provided with counterfactual context, ChatGPT-en baseline accuracy plummets from 89% down to 9%, demonstrating that LLMs trust retrieved false documents over their internal correct knowledge [2309.01431].
- **Acceptability vs. Negative Rejection**: High context utilization does not translate to effective refusal capabilities [2504.17137, 2309.01431]. While models achieve high Context Acceptability (e.g., 80.50% for GPT-4o with nv-embed-v2 in top-5 setups) when relevant context is present [2504.17137], their negative rejection rate (Rej*) when given entirely irrelevant noise reaches a maximum of only 45.00% for ChatGPT in English and 43.33% in Chinese [2309.01431].

---

## Open Challenges

1. **Long-Context Context Relevance Evaluation**: Automated evaluator models struggle to accurately select crucial sentences from long context passages, leading to lower agreement with human annotators on context relevance compared to faithfulness [2309.15217].
2. **Poor Negative Rejection and Refusal Compliance**: LLMs frequently fail to follow instructions to output explicit rejection signals when context is missing or irrelevant, leading to unpredictable responses and hallucinations [2309.01431].
3. **Counterfactual Vulnerability**: LLMs prioritize retrieved false or counterfactual information over correct internal parametric knowledge, resulting in catastrophic accuracy drops down to 9% [2309.01431].
4. **Information Integration Bottlenecks**: LLMs encounter severe accuracy reductions when answers must be integrated across multiple documents, frequently suffering from merging errors, sub-answer omission, and attribute misalignments [2309.01431].
5. **Absence of Ground-Truth Annotations in Domain Corpora**: Medical examination datasets (e.g., MMLU-Med, MedQA-US, MedMCQA) lack ground-truth supporting document labels, preventing direct component-level retrieval evaluation [2402.13178].
6. **High Computational Resource Footprint**: Multi-stage and hybrid RAG implementations (such as SHy or multi-corpus dense retrieval) require substantially greater computational resources compared to standard prompt engineering [2505.04680].
7. **Adversarial & Cross-Encoder Benchmark Coverage**: Current benchmarks predominantly evaluate standard QA contexts, leaving adversarial document attacks and advanced cross-encoder re-ranking configurations unaddressed [2504.17137, 2402.13178].

## References
- [2309.15217] Shahul Es, Jithin James, Luis Espinosa-Anke et al. (2023). *Ragas: Automated Evaluation of Retrieval Augmented Generation*. arXiv:2309.15217.
- [2504.17137] Chanhee Park, Hyeonseok Moon, Chanjun Park et al. (2025). *MIRAGE: A Metric-Intensive Benchmark for Retrieval-Augmented Generation Evaluation*. arXiv:2504.17137.
- [2309.01431] Jiawei Chen, Hongyu Lin, Xianpei Han et al. (2023). *Benchmarking Large Language Models in Retrieval-Augmented Generation*. arXiv:2309.01431.
- [2505.04680] Mario Ceresa, Lorenzo Bertolini, Valentin Comte et al. (2025). *Retrieval Augmented Generation Evaluation for Health Documents*. arXiv:2505.04680.
- [2402.13178] Guangzhi Xiong, Qiao Jin, Zhiyong Lu et al. (2024). *Benchmarking Retrieval-Augmented Generation for Medicine*. arXiv:2402.13178.
