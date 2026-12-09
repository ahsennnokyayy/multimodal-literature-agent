# Multimodal Multi-Agent System for Automated Literature Review and Academic Synthesis

**Courses:** Introduction to Agent AI & Prompt Engineering (joint project)
**Team:** Ahsen Okyay · Nurevşan Çiftçi

A multi-agent system that takes a research topic, finds academic papers, reads their **text, tables and figures**
(with a vision-capable LLM), and writes a grounded, comparative literature review. We also compare **four prompt
strategies** and a **single-agent baseline** on accuracy, citation accuracy and hallucination rate.

> 📌 **Project status:** core pipeline implemented, first end-to-end LLM run pending. See [Progress](#progress) for a detailed checklist.

---

## 1. Problem

Literature reviews are increasingly time-consuming because of the rapid growth of scientific publications.
Standard search tools and text-only RAG pipelines have three weaknesses:

- **Visual blind spots:** benchmark tables, architecture diagrams and training curves are embedded as figures/tables
  and are ignored or mangled by text-only PDF parsers.
- **Single-agent limitations:** one prompt has to search, verify and synthesize at once, which leads to hallucination
  and lost context.
- **Conflicting evidence:** existing tools (e.g. Elicit, PaperQA) summarize single papers well but rarely cross-examine
  conflicting methods and results across papers.

Our system differs in two ways: it **reads tables and figures with a vision model**, and it uses **several agents
that check each other's claims** across papers.

## 2. Objectives

1. **Automated multimodal ingestion** — arXiv retrieval + PDF parsing of prose, tables and figures (Semantic Scholar after the baseline works). 5–10 papers per topic.
2. **Multi-agent design** — Search Agent, Vision & Document Agent, Critic & Synthesizer Agent cooperating via tools and shared state.
3. **Grounding & cross-paper validation** — RAG over ChromaDB and reflection loops; measured with citation accuracy and hallucination rate.
4. **Structured output** — Markdown review with an executive summary, methodology comparison matrix, dataset/benchmark breakdown and open challenges.
5. **Systematic prompt comparison** — basic vs. role-based vs. chain-of-thought vs. reflection.

## 3. Architecture

Orchestrated with **LangGraph** as a state graph:

```
 topic
   │
   ▼
┌──────────────┐   ┌──────────────────────────┐   ┌──────────────┐
│ Search Agent │──▶│ Vision & Document Agent  │──▶│ Synthesizer  │──(basic / role / cot)──┐
└──────────────┘   └──────────────────────────┘   └──────────────┘                        │
 arXiv query,       PyMuPDF text + captions,         ▲        │ (reflection)              │
 LLM ranking,       page image → vision LLM,         │        ▼                           ▼
 PDF download       ChromaDB indexing,               │   ┌──────────┐              ┌──────────┐
                    per-paper structured facts       └───│  Critic  │─(approved)──▶│ Finalize │──▶ Markdown report
                                                (≤2 revisions) └──────────┘              └──────────┘
```

| Agent | File | Responsibility |
|---|---|---|
| **Search Agent** | `litagent/agents/search_agent.py` | Turns the topic into a Boolean arXiv query, ranks candidates by relevance, downloads PDFs |
| **Vision & Document Agent** | `litagent/agents/vision_agent.py` | Parses PDFs, detects table/figure captions, sends page images to the vision LLM, converts tables to Markdown, indexes everything in ChromaDB, extracts a structured fact sheet per paper |
| **Critic & Synthesizer Agent** | `litagent/agents/critic_agent.py` | Writes the comparative review; in reflection mode, verifies every claim and citation against the sources and requests revisions |

**Design decisions**
- **Structured outputs (Pydantic)** for all data passed between agents (`litagent/schemas.py`).
- **References are generated from real arXiv metadata**, not by the LLM, so citations cannot be fabricated.
- **Caching** of search results, vision readings and fact sheets: all prompt strategies for a topic run on *the same papers and the same extractions* (fair comparison), and API cost stays low.
- **Provider-agnostic LLM layer** (`litagent/llm.py`): Gemini by default, switchable to GPT or Claude with one line in `.env`.

## 4. Prompt Engineering Strategies

All prompts live in `litagent/prompts.py`.

| Strategy | Description |
|---|---|
| `basic` | Plain instruction: "write a literature review using these papers" |
| `role` | Role-based system prompt with strict operational boundaries (only provided sources, cite every claim, state conflicts) |
| `cot` | Role + explicit step-by-step analysis before writing (chain-of-thought, stripped from the final report) |
| `reflection` | Role + Critic Agent verification loop (max. 2 revision rounds) |
| *baseline* | Single agent, single prompt, raw text only (no vision, no RAG, no critic) — `baseline.py` |

## 5. Technical Stack

| Component | Technology | Role |
|---|---|---|
| Agent framework | LangGraph | State management, orchestration, conditional routing / loops |
| LLM & vision | Gemini (via LangChain; GPT/Claude supported) | Reasoning, vision extraction, synthesis |
| Document processing | PyMuPDF | Text, layout-sorted reading order, caption detection, table finder, page rendering |
| Vector & retrieval | ChromaDB + all-MiniLM-L6-v2 (Hugging Face) embeddings | Semantic search, grounding |
| External APIs | arXiv API (Semantic Scholar planned) | Paper retrieval |

## 6. Evaluation Plan

Tested on **3 research topics × 5 papers**. For each topic a **hand-written reference answer** is prepared.

| Metric | Definition | How |
|---|---|---|
| Hallucination rate | unsupported claims / all claims | LLM-as-a-judge + manual check of a random sample |
| Citation accuracy | correct citations / all citations | LLM-as-a-judge + manual sample |
| Coverage (accuracy) | reference facts present in the report / all reference facts | vs. hand-written reference answers |
| Table extraction accuracy | correctly read cells / all cells | manual check of 15 tables |
| Latency | seconds per run | logged automatically |

Experiments: 3 topics × (4 prompt strategies + 1 baseline) = **15 runs**.

## 7. Project Structure

```
litagent/
├── main.py                 # run the multi-agent pipeline
├── baseline.py             # single-agent baseline
├── smoke_test.py           # no-API-key test (arXiv, PDF, ChromaDB)
├── app.py                  # Gradio web interface (live demo)
├── notebooks/
│   └── litagent_colab.ipynb  # step-by-step Colab notebook (Turkish explanations)
├── requirements.txt
├── .env.example            # copy to .env and add your API key
├── docs/
│   └── GOREVLER.md         # detailed task guide (Turkish)
└── litagent/
    ├── config.py
    ├── llm.py              # provider-agnostic LLM calls, rate limiting
    ├── schemas.py          # Pydantic models exchanged between agents
    ├── prompts.py          # all prompts + 4 strategies
    ├── cache.py
    ├── graph.py            # LangGraph workflow
    ├── agents/
    │   ├── search_agent.py
    │   ├── vision_agent.py
    │   └── critic_agent.py
    └── tools/
        ├── arxiv_tool.py
        ├── pdf_tool.py
        └── rag_store.py
```

## 8. Setup & Usage

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then put your API key in .env (free Gemini key: https://aistudio.google.com/apikey)
```

```powershell
python smoke_test.py                                                     # works without an API key
python main.py "retrieval augmented generation evaluation" --papers 5 --strategy reflection
python baseline.py "retrieval augmented generation evaluation" --papers 5
python app.py                                                            # web interface
```

**Google Colab:** upload `notebooks/litagent_colab.ipynb` to Colab, add `GOOGLE_API_KEY` under 🔑 Secrets and run the cells top to bottom.

Reports are written to `outputs/` (`.md` report + `.json` run metadata: latency, LLM calls, revisions).

---

## Progress

### Original timeline (from the proposal) and status

| Week | Milestone | Status |
|---|---|---|
| 1 | PoC baseline: Search Agent (arXiv) + summarizer, end-to-end terminal demo | 🟡 Code complete, first LLM run pending |
| 2–3 | Tool & vision integration: PyMuPDF table/figure extraction, Vision Agent, Semantic Scholar | 🟡 Extraction implemented & tested; vision LLM calls untested; Semantic Scholar not started |
| 4–5 | RAG & coordination loops: ChromaDB grounding, Critic ↔ Synthesizer reflection, prompt optimization | 🟡 Implemented, untested with LLM |
| 6 | Evaluation & final delivery: benchmark tests, error analysis, report | ⚪ Not started |

### ✅ Done
- [x] Project proposal submitted (10.11.2026)
- [x] Project structure, configuration, `.env` handling, `.gitignore`
- [x] **arXiv tool** — search + PDF download with caching (*tested*)
- [x] **PDF tool** — page text with multi-column reading order, table/figure caption detection, PyMuPDF table finder, page rendering, text chunking (*tested on 2 papers: captions correctly detected*)
- [x] **ChromaDB RAG store** — indexing + filtered semantic retrieval (*tested*)
- [x] **Search Agent** — LLM query formulation, LLM relevance ranking, fallback search
- [x] **Vision & Document Agent** — vision reading of tables/figures (with rule-based table output as a hint), per-paper structured fact extraction, failed-PDF handling
- [x] **Critic & Synthesizer Agent** — comparative report, critic verification with RAG evidence, revision loop, metadata-based references
- [x] **LangGraph workflow** — compiles; conditional routing for reflection loop (*tested: graph builds*)
- [x] **4 prompt strategies** + single-agent baseline
- [x] Pydantic schemas for all inter-agent data
- [x] Caching for fair comparison and low API cost
- [x] Smoke test without API key (*passes*)
- [x] Fix for SSL certificate errors on Windows (`truststore`)

### 🔲 To do

**Setup & first run**
- [ ] Get Gemini API keys (one per team member — doubles the free quota)
- [ ] First end-to-end run with a real LLM; fix bugs
- [x] Google Colab notebook with step-by-step explanations (`notebooks/litagent_colab.ipynb`)
- [x] Gradio web interface for the live demo (`app.py`) — *implemented, not yet run with an API key*

**System improvements**
- [ ] Semantic Scholar API integration (citation counts for ranking) — *if time allows, as planned in the proposal*
- [ ] Vision prompt / resolution tuning based on table-accuracy results
- [ ] Search prompt tuning based on search precision

**Evaluation**
- [ ] Select 3 research topics
- [ ] Hand-written reference answers for 15 papers
- [ ] Manual table extraction check (15 tables, cell-level accuracy)
- [ ] Search precision check (relevant papers / 5 per topic)
- [ ] Evaluation script: claim extraction, LLM-as-a-judge for hallucination & citation accuracy, coverage vs. reference answers, latency
- [ ] Run all 15 experiments
- [ ] Manually verify 20 random judge decisions (judge–human agreement)
- [ ] Result tables and charts
- [ ] Error analysis (failed PDFs, vision errors, false critic alarms)

**Deliverables**
- [ ] Final report (Introduction, Method, Conclusion, References, Abstract last)
- [ ] 5–10 min presentation video
- [ ] Upload to STIX

### Division of work
- **Ahsen Okyay:** Vision & Document Agent, PDF and table/figure extraction, vision parsing pipeline, table-accuracy evaluation, demo UI.
- **Nurevşan Çiftçi:** Search Agent, Critic & Synthesizer Agent, RAG with ChromaDB, topic selection, reference answers.
- **Both:** LangGraph orchestration, prompt comparison experiments, evaluation, final report and video.

Detailed task guide (Turkish): [`docs/GOREVLER.md`](docs/GOREVLER.md)
