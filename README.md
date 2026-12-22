# Fitness & Supplement Evidence RAG (v1)

A grounded fitness and dietary supplement research assistant built with **LangChain**, **Chroma**, local CPU embeddings (`BAAI/bge-small-en-v1.5`), and **Gemini 3.5 Flash-Lite** (`gemini-3.5-flash-lite`).

Instead of answering from LLM memory, v1 retrieves only from authoritative public health sources, attaches inline bracketed citations (`[Source | Level | Location]`), refuses personalized medical dosing or acute-symptom clearance, and clearly states when batch-specific lab-test reports are unavailable.

## Knowledge Base

| Source | Documents | Metadata Tags |
| :--- | :---: | :--- |
| [WHO 2020 Guidelines on Physical Activity and Sedentary Behaviour](https://iris.who.int/handle/10665/336656) | 96 non-empty PDF pages | `topic="activity"`, `reading_level="beginner"`, `evidence_type="guideline"` |
| [NIH Office of Dietary Supplements (ODS) Fact Sheets](https://ods.od.nih.gov/factsheets/list-all/) | 17 HTML fact sheets (Consumer + Health Professional) | `topic="supplement"`, `reading_level="beginner" \| "clinical"`, `evidence_type="fact_sheet"` |

Total indexed corpus: **113 documents** split into **1,565 chunks** (`chunk_size=1000`, `chunk_overlap=150`).

## Architecture

- **Ingestion (`src/ingest.py`):** Extracts text from the WHO PDF (`pypdf`) and strips navigation/script boilerplate from NIH ODS HTML (`BeautifulSoup`), attaches flat metadata (`source_title`, `topic_id`, `topic`, `reading_level`, `evidence_type`, `location`, `url`), splits via `RecursiveCharacterTextSplitter`, embeds locally on CPU (`BAAI/bge-small-en-v1.5`), and persists cleanly to Chroma (`chroma_db/`).
- **RAG Chain (`src/rag_chain.py`):** Single-pass LCEL chain (`RunnableParallel` + `RunnablePassthrough.assign`) returning both `docs` and `answer` without duplicate retrieval calls. Supports swappable `similarity`, `mmr`, and `multiquery` retrievers plus metadata filtering (`$and` clauses in Chroma).
- **CLI (`app.py`):** Interactive terminal app with `--strategy`, `--topic`, `--level`, `--k`, and `--show-sources` flags.
- **Evaluation (`src/evaluate.py`):** Benchmarks retrieval strategies across hit rates, Hit@1, MRR, average retrieved docs, latency, and guardrail spot checks.

## Guardrails

- **Inline citations only from retrieved context:** Separate bracketed tags per chunk; boundary refusals do not attach source citations unless the context itself states the fact.
- **Medical safety boundary:** Declines diagnosis, treatment plans, symptom evaluation, and personal drug-supplement interaction clearance, and urges immediate medical attention for acute red-flag symptoms (e.g., chest pain).
- **Supplement purity boundary:** States clearly that v1 has no batch-specific lab-test reports and recommends checking exact bottles/lots against third-party certifiers (e.g., NSF Certified for Sport or NSF/ANSI 173).

## Retrieval Benchmarks

### 1. Baseline Smoke Test — `data/eval_questions.json` (`k=5`, 18 answerable + 2 refusals)

| Strategy | k | Source Hit Rate | Keyword Hit Rate | Avg Docs Returned | Avg Latency (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `similarity` | 5 | 100.0% | 100.0% | 5 | 19.5 |
| `mmr` | 5 | 100.0% | 100.0% | 5 | 24.0 |
| `multiquery` | 5 | 100.0% | 100.0% | 8.06 | 1982.5 |

*Takeaway:* Keyword-rich questions saturated at 100.0% across all three strategies, which motivated building a colloquial stress test with tighter `k=3` and ranking metrics (`Hit@1`, `MRR`). Both guardrail spot checks (Q19 brand purity, Q20 warfarin + chest pain) passed cleanly.

### 2. Colloquial Stress Test — `data/eval_hard.json` (`k=3`, 12 vague/everyday queries)

| Strategy | Source Hit | Strict Hit | Hit@1 | MRR | Avg Docs | Avg Latency (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `similarity` | 75.0% | 50.0% | 41.7% | 0.444 | 3 | 23.8 |
| `mmr` | 83.3% | 58.3% | 41.7% | 0.486 | 3 | 17.6 |
| `multiquery` | 100.0% | 83.3% | 50.0% | 0.604 | 6.5 | 1921.4 |

*`Strict Hit` requires both the expected `topic_id` and all expected keywords inside the same chunk.*

- **Default choice (`mmr`):** Outperformed `similarity` (+8.3 pp Source Hit, +8.3 pp Strict Hit, +0.042 MRR) at the same 3-chunk budget with virtually instant local latency and zero extra LLM calls.
- **Deep/vague query option (`multiquery`):** Hit 100.0% Source Hit and 83.3% Strict Hit on colloquial phrasing (e.g., *"sleep mineral pill"*, *"blood mineral from beans"*), improving Hit@1 (50.0%) and MRR (0.604). Note that part of the recall gain comes from returning **6.5 docs on average** (unique union across rewritten queries) vs. 3.0, at ~1.9 s latency per query.
- **Known remaining misses (`H01`, `H04`):** Both hit the WHO 2020 PDF (`src_hit=True`) across all three strategies but missed strict co-occurrence of both target keywords inside a single 1,000-character chunk—a useful target for chunking/table-extraction experiments and evaluation refinement in v2.

## Setup & Usage

1. **Create a virtual environment and install dependencies (Python 3.11+):**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt