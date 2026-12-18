# Architecture Overview

This document tracks how the pieces of **Biomedical Research Assistant** fit together as the project grows across the 8-week roadmap.

## Current Architecture (Week 6 — Day 9)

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
      v (Week 1–4 Analytics & SQL)              v (Week 5 RAG Engine)
+-----------------------------------+   +---------------------------+
| src/inspect_papers.py             |   | src/rag_assistant.py      |
| src/clean_papers.py -> CSV        |   | - Clean HTML + Chunk text |
| src/eda_papers.py   -> PNG charts |   | - TF-IDF + Cosine Sim     |
| src/load_db.py      -> biomed.db  |   | - Uncertainty Threshold   |
| src/query_db.py     -> SQL JOINs  |   | - Grounded Cited Answers  |
| src/analyze_topics.py -> K-Means  |   +---------------------------+
+-----------------------------------+                 |
                  |                                   |
                  +----------------+------------------+
                                   v (Week 6 Web UI)
                         +--------------------+
                         |       app.py       |  (Streamlit 2-Tab App)
                         | - Ask RAG + PubMed |  - Auto-fallback to live
                         |   citation links   |    Europe PMC if cloud
                         | - 3 EDA/ML charts  |  - @st.cache_resource
                         +--------------------+
```

### Components
- **`src/fetch_papers.py`**: Multi-year ingestion (`2016–2025`, `resultType=lite`) saving 300 sample papers + global yearly `hitCount`s.
- **`src/inspect_papers.py` & `src/clean_papers.py`**: Offline Pandas QC audit and reproducible cleaning pipeline (`data/processed/alzheimers_papers_clean.csv`).
- **`src/eda_papers.py`**: 10-year publication growth & top journals summary + Matplotlib PNG charts in `docs/figures/`.
- **`src/load_db.py` & `src/query_db.py`**: Normalized 3-table SQLite database (`data/biomed.db`) + analytical SQL queries (`INNER JOIN`, `LEFT JOIN`, CTEs, `ROW_NUMBER()`).
- **`src/analyze_topics.py`**: Unsupervised ML (`TfidfVectorizer` + `KMeans`) discovering 5 Alzheimer's research themes + `docs/figures/research_themes.png`.
- **`src/fetch_abstracts.py`**: Fetches 100 Alzheimer's papers with full `abstractText` (`resultType=core`, `HAS_ABSTRACT:y`) into `data/raw/alzheimers_abstracts.json`.
- **`src/rag_assistant.py`**: Local Biomedical RAG engine (HTML cleanup, overlapping 120-word chunking, TF-IDF + cosine similarity retrieval, `0.12` uncertainty guard, and structured citations).
- **`app.py`**: Cloud-ready 2-tab **Streamlit** web app. Loads local abstracts if cached (or automatically fetches live from Europe PMC on cloud deployment via `@st.cache_resource`), lets users ask Alzheimer's questions with interactive `top_k` and uncertainty sliders, renders clickable PubMed links, and showcases the 3 EDA/ML charts in Tab 2.

## Planned Evolution
| Stage | Planned Additions |
| :--- | :--- |
| **Week 7 (Day 10)** | Cloud deployment on Streamlit Community Cloud + automated RAG evaluation / test suite |
