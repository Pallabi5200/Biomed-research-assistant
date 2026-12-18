# Architecture Overview

This document tracks how the pieces of **Biomedical Research Assistant** fit together as the project grows across the 8-week roadmap.

## Current Architecture (Week 5 — Day 8)

```text
+-------------------------+   HTTP GET (JSON)     +-----------------------+
| src/fetch_papers.py     | --------------------> |  Europe PMC REST API  |
| src/fetch_abstracts.py  | <-------------------- |  (/rest/search)       |
+-------------------------+  lite (10yr) + core   +-----------------------+
          |                  (full abstracts)
          v  (UTF-8 JSON, gitignored)
+--------------------------------------------------+
| data/raw/alzheimers_papers.json                  |
| data/raw/yearly_publication_counts.json          |
| data/raw/alzheimers_abstracts.json (core)        |
+--------------------------------------------------+
      |                                         |
      v (Week 1–4 Analytics & SQL)              v (Week 5 RAG Pipeline)
+-----------------------------------+   +---------------------------+
| src/inspect_papers.py             |   | src/rag_assistant.py      |
| src/clean_papers.py -> CSV        |   | - Clean HTML + Chunk text |
| src/eda_papers.py   -> PNG charts |   | - TF-IDF + Cosine Sim     |
| src/load_db.py      -> biomed.db  |   | - Uncertainty Threshold   |
| src/query_db.py     -> SQL JOINs  |   | - Grounded Cited Answers  |
| src/analyze_topics.py -> K-Means  |   +---------------------------+
+-----------------------------------+
```

### Components (`src/` Package)
- **`src/fetch_papers.py`**: Multi-year ingestion (`2016–2025`, `resultType=lite`) saving 300 sample papers + global yearly `hitCount`s.
- **`src/inspect_papers.py` & `src/clean_papers.py`**: Offline Pandas QC audit and reproducible cleaning pipeline (`data/processed/alzheimers_papers_clean.csv`).
- **`src/eda_papers.py`**: 10-year publication growth & top journals summary + Matplotlib PNG charts in `docs/figures/`.
- **`src/load_db.py` & `src/query_db.py`**: Normalized 3-table SQLite database (`data/biomed.db`) + analytical SQL queries (`INNER JOIN`, `LEFT JOIN`, CTEs, `ROW_NUMBER()`).
- **`src/analyze_topics.py`**: Unsupervised ML (`TfidfVectorizer` + `KMeans`) discovering 5 Alzheimer's research themes + `docs/figures/research_themes.png`.
- **`src/fetch_abstracts.py`**: Fetches 100 Alzheimer's papers with full `abstractText` (`resultType=core`, `HAS_ABSTRACT:y`) into `data/raw/alzheimers_abstracts.json`.
- **`src/rag_assistant.py`**: Local Biomedical RAG engine. Strips HTML from abstracts, splits text into overlapping 120-word chunks (`overlap=30`), indexes them with TF-IDF, retrieves top-k passages via cosine similarity, enforces a `0.12` confidence threshold (explicitly abstaining when evidence is insufficient), and formats grounded answers with real `PMID`/journal/year citations.

## Planned Evolution
| Stage | Planned Additions |
| :--- | :--- |
| **Week 6–7** | LLM synthesis layer (optional API-backed generation on top of retrieved chunks), interactive web app (e.g., Streamlit), evaluation & deployment |
