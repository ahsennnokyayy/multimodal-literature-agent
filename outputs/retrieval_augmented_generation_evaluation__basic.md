# Literature Review: retrieval augmented generation evaluation

## Executive Summary

Retrieval-Augmented Generation (RAG) frameworks enhance Large Language Models (LLMs) by integrating external knowledge sources, reducing hallucinations and extending parametric memory. However, rigorously evaluating RAG architectures presents multi-faceted challenges due to complex interactions between retrieval pipelines, context quality, and generator dynamics. Recent literature highlights three primary paradigms in RAG evaluation: reference-free metric frameworks [2309.15217], fine-grained diagnostic capability benchmarks [2309.01431, 2504.17137], and specialized domain-specific evaluation toolkits in fields such as healthcare and medicine [2402.13178, 2505.04680]. Evaluators focus on measuring component-level retrieval accuracy, generator context-adaptability, faithfulness to retrieved context, noise robustness, negative context rejection, and counterfactual resilience.

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
| --- | --- | --- | --- | --- |
| [2309.15217] | Reference-free automated evaluation framework (Ragas) using LLMs to assess Faithfulness, Answer Relevance, and Context Relevance without ground-truth answers. | WikiEval | Human agreement accuracy: Faithfulness (0.95 vs GPT Score 0.72), Answer Relevance (0.78 vs GPT Score 0.52), Context Relevance (0.70 vs GPT Score 0.63). | Context relevance assessment degrades in long contexts; lower human agreement on subtle answer variations. |
| [2504.17137] | Metric-intensive benchmark (MIRAGE) and data filtering pipeline assessing RAG adaptability metrics: Noise Vulnerability (NV), Context Acceptability (CA), Insensitivity, and Misinterpretation. | MIRAGE (derived from PopQA, IfQA, NQ, DROP, TriviaQA, Wikipedia Dump) | Pairing GPT-4o with nv-embed-v2 yields lowest NV (15.38) and highest CA (75.76); nv-embed-v2 achieves top Top-1 retrieval F1 of 73.92. | Small proportion of residual false labels may remain post-filtering; limited to standard QA contexts. |
| [2309.01431] | Capability diagnostic benchmark (RGB) establishing four evaluation testbeds: Noise Robustness, Negative Rejection, Information Integration, and Counterfactual Robustness across English and Chinese LLMs. | Retrieval-Augmented Generation Benchmark (RGB) | ChatGPT noise robustness accuracy drops from 96.33% to 76.00% at 0.8 noise ratio; max evaluated rejection rate (Rej*) reaches only 45.00%; counterfactual accuracy plummets to 9%. | Models struggle significantly with negative rejection, information integration, and following explicit rejection instructions. |
| [2505.04680] | Multifactorial experiment framework (RAGEv) evaluating 5 retrieval pipelines (Vector, Full-text, Hybrid, SHy, ColBERTv2) against non-RAG baselines across 720 experiments. | RAGEv-Bench (PubMedQA, RP, VHT, AMR) | Single Hybrid (SHy) pipeline achieves highest average precision (0.85) on PubMedQA; RAG consistently outperforms non-RAG baselines across metrics. | High computational overhead compared to prompt engineering; requires further refinement for daily policy deployment. |
| [2402.13178] | Medical RAG toolkit (MedRAG) evaluating 41 combinations of corpora, retrievers, and LLMs across medical examination and literature datasets. | MMLU-Med, MedQA-US, MedMCQA, PubMedQA*, BioASQ-Y/N | MedRAG improves GPT-4 average accuracy from 73.44% (CoT) to 79.97%, and GPT-3.5 from 60.69% to 71.57% (MedCorp + RRF-4). | Examination datasets lack ground-truth document annotations; cross-encoder rerankers and full PMC articles were not evaluated. |

## Datasets & Benchmarks

RAG evaluation relies on diverse open-domain and domain-specific benchmarks designed to stress-test retrieval precision and LLM generator behavior:

*   **Open-Domain & Diagnostic Benchmarks:**
    *   **WikiEval [2309.15217]:** Curated to evaluate reference-free metrics across faithfulness, answer relevance, and context relevance using Wikipedia-derived question-context-answer triples.
    *   **RGB (Retrieval-Augmented Generation Benchmark) [2309.01431]:** A bilingual (English and Chinese) diagnostic corpus split into four specific testbeds: noise robustness (evaluating performance under varying noise ratios from 0.0 to 0.8), negative rejection (all-noise contexts), information integration (multi-document synthesis), and counterfactual robustness.
    *   **MIRAGE (General QA) [2504.17137]:** A large-scale benchmark comprising 7,560 question-answering instances mapped to a retrieval pool of 37,800 entries built from PopQA, IfQA, Natural Questions (NQ), DROP, TriviaQA, and a 16.8M chunk Wikipedia dump.

*   **Medical & Healthcare Benchmarks:**
    *   **MIRAGE (Medical) [2402.13178]:** Benchmark containing 7,663 medical questions across five dataset tasks: medical board examinations (MMLU-Med, MedQA-US, MedMCQA) and scientific literature QA (PubMedQA*, BioASQ-Y/N). Evaluation is tied to massive medical corpora including PubMed (23.9M docs), StatPearls, Medical Textbooks, Wikipedia, and the combined MedCorp (54.2M snippets).
    *   **RAGEv-Bench [2505.04680]:** A healthcare-specific evaluation framework covering domain documents (PubMedQA, RP, VHT, AMR) across structured query conditions (relevant-only, noisy, noise-only, and counterfactual collections).

## Agreements and Conflicting Findings

### Core Agreements
1.  **RAG Superiority Over Non-RAG Baselines:** Across general QA and specialized domains, integrating retrieved context substantially boosts performance over standard zero-shot or Chain-of-Thought (CoT) prompting. In medical QA, MedRAG improves LLM accuracy by up to 18% [2402.13178], while RAGEv demonstrates consistent gains across all metric dimensions over vanilla LLMs [2505.04680]. Similarly, GPT-4o accuracy rises from 45.82% in base execution to 91.14% when supplied with oracle context [2504.17137].
2.  **Superiority of Hybrid Retrieval Mechanisms:** Hybrid retrieval pipelines combining sparse lexical search (e.g., BM25) and dense semantic embeddings via Reciprocal Rank Fusion (RRF) or Single Hybrid strategies consistently outperform single-retriever baselines. MedRAG finds RRF-4 combining BM25, Contriever, SPECTER, and MedCPT achieves peak performance [2402.13178], matching findings in RAGEv where the Single Hybrid (SHy) pipeline yields the highest precision (0.85) [2505.04680].
3.  **Vulnerability to Irrelevant and Noisy Contexts:** Generator accuracy monotonically degrades as the ratio of noisy or irrelevant documents increases [2309.01431, 2504.17137].

### Conflicting Findings & Nuances
1.  **Internal Knowledge vs. External Context Overriding (Counterfactual Robustness):** RGB reports that LLMs exhibit high susceptibility to counterfactual documents; when presented with false external context, ChatGPT's accuracy plummets from 89% down to 9%, frequently trusting retrieved errors over internal correct knowledge [2309.01431]. Conversely, metric assessments in MIRAGE show that state-of-the-art LLMs (e.g., GPT-4o) retain high context acceptability (75.76% to 80.50%) and lower noise vulnerability (10.64 to 15.38) when paired with advanced dense retrievers like nv-embed-v2 [2504.17137].
2.  **Impact of Corpus Domain Specialization:** MedRAG demonstrates that broad, multi-source corpora (MedCorp combining PubMed, Wikipedia, StatPearls, and Textbooks) significantly outperform single specialized domain corpora (e.g., StatPearls alone or Textbooks alone) due to coverage constraints [2402.13178]. In contrast, healthcare document synthesis evaluations in RAGEv indicate that single hybrid pipelines tuned to document structural boundaries (SHy) are necessary to capture horizontal domain knowledge effectively [2505.04680].

## Open Challenges

*   **Negative Rejection Deficits:** Current LLMs struggle significantly when retrieved documents contain no relevant information. Rejection rates for negative contexts remain under 45% for top models like ChatGPT, with models frequently hallucinating answers based on irrelevant noise rather than outputting explicit rejection signals [2309.01431].
*   **Position Bias and "Lost-in-the-Middle" Effects:** Retrieval performance degrades based on context ordering. MedRAG identifies a U-shaped accuracy curve dependent on the position of ground-truth snippets within prompt context windows [2402.13178]. Furthermore, evaluating context relevance becomes increasingly unreliable in long-context scenarios [2309.15217].
*   **Information Integration across Fragmented Contexts:** When answering complex questions requiring multi-document synthesis, LLMs exhibit high failure rates due to merging errors, ignoring sub-answers, or misaligning entity relationships [2309.01431].
*   **Computational and Operational Overhead:** Deploying multi-stage RAG pipelines (such as hybrid search with reranking or ColBERTv2 late interaction) requires significantly higher computational power and storage overhead compared to baseline prompting, posing deployment barriers for real-time application in policy and healthcare environments [2505.04680].

## References
- [2309.15217] Shahul Es, Jithin James, Luis Espinosa-Anke et al. (2023). *Ragas: Automated Evaluation of Retrieval Augmented Generation*. arXiv:2309.15217.
- [2504.17137] Chanhee Park, Hyeonseok Moon, Chanjun Park et al. (2025). *MIRAGE: A Metric-Intensive Benchmark for Retrieval-Augmented Generation Evaluation*. arXiv:2504.17137.
- [2309.01431] Jiawei Chen, Hongyu Lin, Xianpei Han et al. (2023). *Benchmarking Large Language Models in Retrieval-Augmented Generation*. arXiv:2309.01431.
- [2505.04680] Mario Ceresa, Lorenzo Bertolini, Valentin Comte et al. (2025). *Retrieval Augmented Generation Evaluation for Health Documents*. arXiv:2505.04680.
- [2402.13178] Guangzhi Xiong, Qiao Jin, Zhiyong Lu et al. (2024). *Benchmarking Retrieval-Augmented Generation for Medicine*. arXiv:2402.13178.
