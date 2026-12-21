# Literature Review: retrieval augmented generation evaluation

## Executive Summary

Evaluating Retrieval-Augmented Generation (RAG) systems requires addressing both retrieval quality and language model context processing [2504.17137]. Recent literature focuses on four main paradigms: reference-free automated metrics [2309.15217], systematic diagnostic testbeds [2309.01431], fine-grained adaptability benchmarks [2504.17137], and domain-specific evaluations in specialized fields like healthcare and medicine [2505.04680], [2402.13178]. Key findings confirm that incorporating RAG components consistently improves LLM generation accuracy over standard zero-shot or chain-of-thought (CoT) prompting [2505.04680], [2402.13178]. However, models exhibit significant vulnerabilities to noisy context [2309.01431], [2504.17137], counterfactual information [2309.01431], and negative rejection tasks where documents lack the required answer [2309.01431].

---

## Methodology Comparison Matrix

| Paper | Approach | Datasets | Key Metric/Result | Limitation |
| --- | --- | --- | --- | --- |
| **[2309.15217]** | Automated reference-free evaluation framework (Ragas) using LLM-as-a-judge for component metrics. | WikiEval | High agreement with human annotators: Faithfulness (0.95), Answer Relevance (0.78), Context Relevance (0.70). | Context relevance agreement is lower because ChatGPT struggles to select key sentences in long contexts [2309.15217]. |
| **[2504.17137]** | RAG adaptability benchmark (MIRAGE 2025) across multi-layered filtering and diverse retriever-LLM setups. | MIRAGE, PopQA, IfQA, NQ, DROP, TriviaQA, Wikipedia Dump | Pairing GPT-4o with nv-embed-v2 yields top performance (Top-1 Noise Vulnerability 15.38, Context Acceptability 75.76); NV retriever achieves top-1 F1 of 73.92. | A small proportion of false labels may remain post-filtering; lacks complex adversarial scenarios [2504.17137]. |
| **[2309.01431]** | Diagnostic capability benchmark (RGB) evaluating noise, negative rejection, integration, and counterfactuals. | RGB (English & Chinese) | ChatGPT noise robustness drops from 96.33% to 76.00% (0.8 noise ratio); counterfactual context drops accuracy from 89% to 9%. | LLMs fail to strictly follow rejection instructions and over-trust false retrieved facts [2309.01431]. |
| **[2505.04680]** | Multifactorial 720-experiment framework (RAGEv) comparing 5 retrieval pipelines vs non-RAG baselines. | RAGEv-Bench, PubMedQA, RP, VHT, AMR | SHy (Single Hybrid) pipeline achieves 0.85 average precision on PubMedQA binary questions; RAG consistently beats non-RAG baselines. | RAG pipelines demand significantly higher computational power than prompt engineering; additional tool consistency efforts required [2505.04680]. |
| **[2402.13178]** | Medical RAG benchmark (MIRAGE 2024 / MedRAG) evaluating 41 corpus-retriever-LLM configurations under QOR. | MMLU-Med, MedQA-US, MedMCQA, PubMedQA*, BioASQ-Y/N | MedRAG boosts accuracy by up to 18% over CoT; GPT-4 accuracy increases from 73.44% to 79.97%. | Examination datasets lack ground-truth snippet labels; excludes full-text PMC articles and cross-encoder re-rankers [2402.13178]. |

---

## Datasets & Benchmarks

RAG evaluation relies on both general-knowledge datasets and domain-specific benchmarks:

- **General-Domain Benchmarks**: 
  - **WikiEval**: Used by Ragas to evaluate reference-free metrics against human annotations across faithfulness and relevance [2309.15217].
  - **MIRAGE (2025)**: A benchmark comprising 7,560 QA instances mapped to a 37,800-entry retrieval pool derived from PopQA, IfQA, NQ, DROP, TriviaQA, and Wikipedia [2504.17137].
  - **RGB (Retrieval-Augmented Generation Benchmark)**: An English and Chinese corpus designed to isolate 4 core capabilities: noise robustness, negative rejection, information integration, and counterfactual robustness [2309.01431].

- **Medical & Healthcare Benchmarks**:
  - **MIRAGE (2024)**: A medical QA benchmark consisting of 7,663 questions covering five datasets: MMLU-Med (1,089 questions), MedQA-US (1,273 questions), MedMCQA (4,183 questions), PubMedQA* (500 questions), and BioASQ-Y/N (618 questions) [2402.13178]. *Note: MIRAGE in [2402.13178] refers to a medical benchmark, distinct from the metric-intensive benchmark MIRAGE in [2504.17137].*
  - **RAGEv-Bench & Healthcare Collections**: Evaluates medical knowledge extraction across datasets including PubMedQA, RP, VHT, and AMR using diverse document collection settings (Relevant, Some noise, Noise only, Contrafactual) [2505.04680].

---

## Agreements and Conflicting Findings

### Key Points of Agreement
1. **RAG Superiority over Non-RAG/CoT**: Incorporating retrieved context consistently improves generation quality compared to baseline LLMs without retrieval [2505.04680] or Chain-of-Thought (CoT) prompting [2402.13178]. MedRAG improves average accuracy across six LLMs by up to 18% over CoT [2402.13178].
2. **Dense Retriever Variations**: Basic dense retrievers like Contriever systematically underperform compared to advanced semantic or hybrid retrievers [2504.17137], [2402.13178]. For example, Contriever yields high Noise Vulnerability (35.73 with GPT-4o) compared to nv-embed-v2 (15.38) [2504.17137], and scores lower accuracy than BM25, MedCPT, and Reciprocal Rank Fusion (RRF) on MedCorp [2402.13178].
3. **Vulnerability to Noise**: Document noise directly degrades LLM generation accuracy across benchmarks [2309.01431], [2504.17137]. In RGB, increasing the noise ratio from 0 to 0.8 reduces ChatGPT accuracy from 96.33% to 76.00% in English [2309.01431].

### Explicit Conflicts and Differences

```
+-----------------------------------------------------------------------------------+
|                            PUBMEDQA PERFORMANCE METRICS                           |
|                                                                                   |
|  [2505.04680] RAGEv Framework                      [2402.13178] MedRAG Benchmark  |
|  Metric: Average Precision                         Metric: Accuracy (%)           |
|  Task: Binary (Yes/No) Questions                   Task: 3-Option Multiple Choice |
|  Result: SHy Pipeline = 0.85 Precision             Result: GPT-4 MedRAG = 70.60%  |
+-----------------------------------------------------------------------------------+
```

1. **PubMedQA Evaluation Metrics and Findings**:
   - **RAGEv [2505.04680]**: Evaluates binary yes/no questions from PubMedQA, reporting that the Single Hybrid (SHy) pipeline achieves an average precision of 0.85.
   - **MedRAG [2402.13178]**: Evaluates a 500-question subset (PubMedQA*) using accuracy (%), reporting that GPT-4 achieves 70.60% accuracy with MedRAG (up from 39.60% CoT) and GPT-3.5 achieves 67.40% (up from 36.00% CoT).
   - **Explanation**: The discrepancy in absolute numbers stems from different metric choices (Precision vs. Accuracy) and different task reformulations (binary yes/no vs 3-option multiple choice) [2505.04680], [2402.13178].

2. **Internal Knowledge Prior vs. External Context Over-Trust**:
   - **RGB [2309.01431]**: Reports that LLMs trust external false context over internal knowledge; ChatGPT's baseline accuracy of 89% drops to 9% when presented with counterfactual documents.
   - **MIRAGE (2025) [2504.17137]**: Measures Context Insensitivity (failure to use provided context, relying on internal knowledge instead) and reports low rates for models like GPT-4o (8.29%) and GPT-3.5 (8.44%), but higher rates for Llama2-7B (16.37%).
   - **Explanation**: Differences arise because RGB explicitly injects conflicting counterfactual facts into positive context [2309.01431], whereas MIRAGE isolates general context reliance across standard QA pairs [2504.17137].

---

## Open Challenges

- **Context Selection and Subtlety in Automated Evaluation**: Reference-free LLM evaluators struggle to evaluate context relevance in long text passages and exhibit lower agreement with human annotators when candidate answers contain subtle differences [2309.15217].
- **Negative Rejection and Refusal Failure**: Current LLMs struggle significantly with negative rejection (recognizing when retrieved context does not contain the answer) [2309.01431]. Evaluated rejection rates for ChatGPT reach a maximum of only 45.00% in English, with models frequently hallucinating answers instead of outputting rejection signals [2309.01431].
- **Information Integration and Multi-Document Reasoning**: Integrating facts across multiple documents remains a key bottleneck; models frequently suffer from merging, ignoring, or misaligning information [2309.01431].
- **Domain Benchmark Limitations**: Medical benchmarks lack ground-truth snippet labels for examination-style datasets (e.g., MMLU-Med, MedQA-US, MedMCQA), preventing snippet-level retrieval evaluations [2402.13178]. Additionally, evaluation of full-text PMC articles and cross-encoder re-rankers remains unaddressed in MedRAG [2402.13178].
- **Computational Overhead**: Deploying multi-stage RAG pipelines (such as SHy or hybrid reranking) demands substantially higher compute resources than standard prompt engineering, creating deployment trade-offs that are not fully benchmarked [2505.04680].

## References
- [2309.15217] Shahul Es, Jithin James, Luis Espinosa-Anke et al. (2023). *Ragas: Automated Evaluation of Retrieval Augmented Generation*. arXiv:2309.15217.
- [2504.17137] Chanhee Park, Hyeonseok Moon, Chanjun Park et al. (2025). *MIRAGE: A Metric-Intensive Benchmark for Retrieval-Augmented Generation Evaluation*. arXiv:2504.17137.
- [2309.01431] Jiawei Chen, Hongyu Lin, Xianpei Han et al. (2023). *Benchmarking Large Language Models in Retrieval-Augmented Generation*. arXiv:2309.01431.
- [2505.04680] Mario Ceresa, Lorenzo Bertolini, Valentin Comte et al. (2025). *Retrieval Augmented Generation Evaluation for Health Documents*. arXiv:2505.04680.
- [2402.13178] Guangzhi Xiong, Qiao Jin, Zhiyong Lu et al. (2024). *Benchmarking Retrieval-Augmented Generation for Medicine*. arXiv:2402.13178.
