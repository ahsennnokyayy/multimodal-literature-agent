# Literature Review: retrieval augmented generation evaluation

## Executive Summary

Evaluation of Retrieval-Augmented Generation (RAG) systems has expanded across automated evaluation frameworks, diagnostic capability benchmarks, component-specific metrics, and specialized domain applications [2309.15217], [2504.17137], [2309.01431], [2505.04680], [2402.13178]. Automated reference-free evaluation tools such as Ragas evaluate context relevance, faithfulness, and answer relevance without requiring annotated human ground truths [2309.15217]. Diagnostic benchmarks such as the Retrieval-Augmented Generation Benchmark (RGB) isolate critical bottleneck capabilities including noise robustness, negative rejection, information integration, and counterfactual robustness [2309.01431]. Recent metric-intensive benchmarks such as MIRAGE (2025) quantify fine-grained component adaptability through measures like Noise Vulnerability and Context Acceptability [2504.17137].

Across domain-specific domains such as healthcare and medicine, benchmarks like MedRAG/MIRAGE (2024) and RAGEv demonstrate that integrating retrieval components consistently boosts large language model (LLM) performance over non-RAG baselines and Chain-of-Thought (CoT) prompting [2505.04680], [2402.13178]. However, systematic evaluations across all benchmarks highlight persistent failure modes: LLMs struggle to reject unanswerable queries when retrieved contexts contain only noise [2309.01431], frequently over-rely on counterfactual or incorrect retrieved documents over internal knowledge [2309.01431], and suffer performance degradation in the presence of long or complex contexts [2309.15217], [2402.13178].

---

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
| --- | --- | --- | --- | --- |
| [2309.15217] | Automated reference-free LLM-based evaluation framework (Ragas) assessing Faithfulness, Answer Relevance, and Context Relevance. | WikiEval [2309.15217] | High pairwise human agreement accuracy: 0.95 for Faithfulness, 0.78 for Answer Relevance, and 0.70 for Context Relevance [2309.15217]. | ChatGPT struggles to extract crucial context sentences in long contexts; lower agreement on subtle answer variations [2309.15217]. |
| [2504.17137] | Component-specific evaluation benchmark (MIRAGE 2025) evaluating RAG adaptability metrics via multi-layered data filtering. | MIRAGE benchmark (derived from PopQA, IfQA, NQ, DROP, TriviaQA, Wikipedia Dump) [2504.17137] | Top-1 retrieval F1 of 73.92 (nv-embed-v2); GPT-4o + nv-embed-v2 yields lowest Noise Vulnerability (15.38) and highest Context Acceptability (75.76) [2504.17137]. | Potential residual false labels despite filtering; focuses on standard QA contexts without complex adversarial examples [2504.17137]. |
| [2309.01431] | Diagnostic benchmark (RGB) evaluating 6 representative LLMs across 4 testbeds: noise robustness, negative rejection, information integration, and counterfactual robustness. | Retrieval-Augmented Generation Benchmark (RGB; English & Chinese) [2309.01431] | ChatGPT English accuracy drops from 96.33% (0 noise) to 76.00% (0.8 noise); negative rejection rate maxes out at 45.00% (EN); counterfactual accuracy drops from 89% to 9% [2309.01431]. | LLMs struggle with negative rejection, information integration, counterfactual context, and fail to output explicit rejection signals [2309.01431]. |
| [2505.04680] | Multifactorial experimental evaluation framework (RAGEv, 720 experiments) comparing 5 retrieval pipelines against non-RAG baselines. | RAGEv-Bench, PubMedQA, RP, VHT, AMR [2505.04680] | RAG outperforms non-RAG baselines across all metrics; Single Hybrid (SHy) achieves highest average precision (0.85) on PubMedQA [2505.04680]. | High computational resource demands compared to prompt engineering; requires further customization for policy tasks [2505.04680]. |
| [2402.13178] | Medical benchmark (MIRAGE 2024) and MedRAG toolkit evaluating 41 combinations of corpora, retrievers, and LLMs using Question-Only Retrieval (QOR). | MMLU-Med, MedQA-US, MedMCQA, PubMedQA*, BioASQ-Y/N [2402.13178] | MedRAG improves LLM accuracy by up to 18% over CoT; GPT-4 accuracy increases from 73.44% to 79.97%; GPT-3.5 reaches 71.57% with MedCorp + RRF-4 [2402.13178]. | Examination datasets lack ground-truth document labels; PMC full-text articles and cross-encoder re-rankers were not evaluated [2402.13178]. |

---

## Datasets & Benchmarks

Evaluation efforts rely on both general-domain benchmarks and specialized, domain-specific corpora:

- **General-Domain Benchmarks and Data Pools**:
  - **WikiEval**: Used by Ragas to evaluate reference-free metrics against human annotations [2309.15217].
  - **MIRAGE (2025)**: A benchmark containing 7,560 QA instances mapped to a 37,800 retrieval pool derived from 16.8 million Wikipedia chunks, combining source data from PopQA, IfQA, NQ, DROP, TriviaQA, and a Wikipedia Dump [2504.17137].
  - **Retrieval-Augmented Generation Benchmark (RGB)**: A bilingual (English and Chinese) diagnostic corpus divided into four testbeds covering noise robustness, negative rejection, information integration, and counterfactual robustness [2309.01431].

- **Medical & Healthcare Evaluation Sets**:
  - **MIRAGE (2024 Medical Benchmark)**: Comprises 7,663 medical QA questions spanning five datasets: examination benchmarks (MMLU-Med, MedQA-US, MedMCQA) and medical literature datasets (PubMedQA*, BioASQ-Y/N) [2402.13178].
  - **RAGEv Datasets**: Evaluates health document synthesis across RAGEv-Bench, PubMedQA, RP, VHT, and AMR datasets [2505.04680].

- **Corpora and Indexing Collections**:
  - **MedRAG Corpora**: Includes PubMed (23.9 million documents/snippets), StatPearls (9.3k documents / 301.2k snippets), Textbooks (18 documents / 125.8k snippets), Wikipedia (6.5 million documents / 29.9 million snippets), and MedCorp (30.4 million raw documents / 54.2 million snippets) [2402.13178].
  - **Wikipedia Dump (2025)**: Comprises 6.8 million documents tokenized into 16.8 million chunks for retrieval testing [2504.17137].

---

## Agreements and Conflicting Findings

### Areas of Agreement

1. **RAG Superiority Over Non-RAG Baselines**: Multiple studies confirm that augmenting LLMs with retrieved external context significantly enhances performance compared to non-RAG or standard Chain-of-Thought (CoT) prompting [2505.04680], [2402.13178]. In medical benchmarks, MedRAG improves backbone LLM accuracy by up to 18% over CoT prompting, raising GPT-4 average accuracy from 73.44% to 79.97% and GPT-3.5 average accuracy from 60.69% to 71.57% [2402.13178]. Similarly, RAGEv demonstrates marked improvements across accuracy, ROUGE, and BERTScore metrics when adding RAG components compared to baseline LLMs without RAG [2505.04680].
2. **Performance Degradation Under Contextual Noise**: Contextual noise consistently harms generation quality [2309.01431], [2504.17137]. In RGB evaluations, increasing the noise ratio from 0 to 0.8 drops ChatGPT's English accuracy from 96.33% to 76.00% and Chinese accuracy from 95.67% to 70.67% [2309.01431]. In MIRAGE (2025), retriever selection directly modulates Noise Vulnerability; for example, pairing GPT-4o with Contriever yields a high Noise Vulnerability of 35.73, whereas pairing it with nv-embed-v2 reduces Noise Vulnerability to 15.38 [2504.17137].
3. **Advantage of Hybrid and Reciprocal Rank Fusion Retrieval**: Hybrid and fused retrieval strategies outperform standalone sparse or dense models [2505.04680], [2402.13178]. RAGEv finds that the Single Hybrid (SHy) pipeline consistently yields the highest average precision (0.85 on PubMedQA) [2505.04680], while MedRAG achieves its peak GPT-3.5 average accuracy (71.57%) using the MedCorp corpus combined with an RRF-4 (Reciprocal Rank Fusion) retriever [2402.13178].

### Conflicting and Differing Findings

1. **Impact of External False Context on Internal LLM Knowledge**: RGB reports that LLMs severely over-rely on external retrieved documents, even when those documents contain counterfactual information [2309.01431]. When provided with counterfactual documents, ChatGPT’s baseline accuracy of 89% without documents plummets to 9% ($Acc_{doc}$), yielding an error correction rate of only 57.14% [2309.01431]. Conversely, context capability evaluations in MIRAGE (2025) indicate that LLMs effectively leverage mixed contexts without complete failure: GPT-4o accuracy rises from 45.82% in the Base setting (no context) to 87.49% in Mixed Context and 91.14% in Oracle Context, maintaining a low Context Insensitivity score of 8.29% [2504.17137]. This divergence occurs because RGB specifically constructs contradictory counterfactual documents to test knowledge override [2309.01431], whereas MIRAGE (2025) measures context capabilities using standard multi-chunk retrieval pools [2504.17137].
2. **Evaluation Sensitivity to Context Length vs Snippet Quantity**: Ragas identifies Context Relevance as the most challenging quality dimension to evaluate, reporting that ChatGPT struggles to extract essential sentences when context lengths increase [2309.15217]. In contrast, MedRAG evaluations demonstrate log-linear accuracy scaling for retrieved snippet counts up to $k \le 32$, while revealing a U-shaped "lost-in-the-middle" accuracy variation tied to the physical positioning of ground-truth snippets inside the prompt [2402.13178].

---

## Open Challenges

- **Negative Rejection Deficits**: Current LLMs struggle to reject unanswerable queries when external documents lack relevant information [2309.01431]. In RGB benchmarks, ChatGPT's evaluated negative rejection rate ($Rej^*$) reaches a maximum of only 45.00% in English and 43.33% in Chinese, frequently producing hallucinated answers based on noisy context rather than issuing explicit rejection signals [2309.01431].
- **Multi-Document Information Integration**: Consolidating dispersed information across multiple retrieved passages remains a major vulnerability [2309.01431]. LLMs frequently suffer from merging errors (combining separate facts incorrectly), ignoring errors (omitting key facts), and misalignment errors when integrating details across sources [2309.01431].
- **Counterfactual and Adversarial Vulnerability**: When retrieved context contains false information, LLMs tend to trust the retrieved context over their internal correct knowledge [2309.01431]. Existing benchmarks highlight the need for further evaluation datasets featuring complex adversarial examples [2504.17137].
- **Evaluation Granularity and Label Scarcity**: Reference-free metrics exhibit lower human agreement when candidate answers have subtle quality differences [2309.15217]. Additionally, medical QA examination datasets often lack ground-truth supporting document labels, constraining automated retrieval performance evaluations [2402.13178].
- **Resource Costs and Position Biases**: Deploying multi-pipeline RAG architectures requires significantly more computational power and storage resources than standard prompt engineering [2505.04680], while increasing retrieved snippet counts introduces positional biases such as the U-shaped "lost-in-the-middle" effect [2402.13178].

## References
- [2309.15217] Shahul Es, Jithin James, Luis Espinosa-Anke et al. (2023). *Ragas: Automated Evaluation of Retrieval Augmented Generation*. arXiv:2309.15217.
- [2504.17137] Chanhee Park, Hyeonseok Moon, Chanjun Park et al. (2025). *MIRAGE: A Metric-Intensive Benchmark for Retrieval-Augmented Generation Evaluation*. arXiv:2504.17137.
- [2309.01431] Jiawei Chen, Hongyu Lin, Xianpei Han et al. (2023). *Benchmarking Large Language Models in Retrieval-Augmented Generation*. arXiv:2309.01431.
- [2505.04680] Mario Ceresa, Lorenzo Bertolini, Valentin Comte et al. (2025). *Retrieval Augmented Generation Evaluation for Health Documents*. arXiv:2505.04680.
- [2402.13178] Guangzhi Xiong, Qiao Jin, Zhiyong Lu et al. (2024). *Benchmarking Retrieval-Augmented Generation for Medicine*. arXiv:2402.13178.
