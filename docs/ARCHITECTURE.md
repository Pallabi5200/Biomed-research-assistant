# Architecture Overview

This document tracks how the pieces of **Biomedical Research Assistant** fit together as the project grows across the 8-week roadmap.

## Current Architecture (Week 1 — Day 2)

```text
+-------------------+      HTTP GET (JSON)      +-----------------------+
|  fetch_papers.py  | ------------------------> |  Europe PMC REST API  |
|  (Python/requests)| <------------------------ |  (/rest/search)       |
+-------------------+   200 lite paper records  +-----------------------+
          |
          v  (UTF-8 JSON)
+-----------------------------------+
|  data/raw/alzheimers_papers.json  |   (local cache, gitignored)
+-----------------------------------+
          |
          v  (load & select 6 fields)
+-------------------+
| inspect_papers.py |  --> Terminal Inspection Report
| (Python/pandas)   |      (shape, dtypes, missing values, preview)
+-------------------+
```

### Components
- **`fetch_papers.py`**: Ingestion script. Queries Europe PMC for 200 Alzheimer's papers (`resultType=lite`), saves the raw JSON locally to `data/raw/alzheimers_papers.json`, and previews the first 5 papers.
- **`inspect_papers.py`**: Offline inspection script. Loads the saved raw JSON into a Pandas DataFrame with 6 core metadata fields (`pmid`, `title`, `pubYear`, `journalTitle`, `authorString`, `citedByCount`) and prints shape, column data types, missing-value counts, and a 5-row preview.

### Key Design Decisions
- **Isolated environment (`.venv` + `requirements.txt`):** Tracks minimal dependencies (`requests`, `pandas`) for reproducibility.
- **Raw JSON cache (`data/raw/`):** Separates network ingestion from local analysis so inspection/cleaning scripts run offline without hammering the API.
- **Gitignored `data/` folder:** Keeps downloaded datasets out of version control; running `fetch_papers.py` reproduces the raw dataset cleanly.
- **Flat root layout (Week 1):** Kept `fetch_papers.py` and `inspect_papers.py` at the root for simplicity; planned to refactor into `src/` as cleaning and EDA modules grow.

## Planned Evolution
| Stage | Planned Additions |
| :--- | :--- |
| **Week 1–2** | `src/` package, Pandas cleaning pipeline (`data/processed/`), EDA & publication trend plots |
| **Week 3–4** | SQLite schema & loader, analytical SQL queries (joins/CTEs), ML/analytics module |
| **Week 5–7** | Document chunking, retrieval/RAG pipeline with citations, uncertainty handling, deployment |
