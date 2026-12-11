# Architecture Overview

This document tracks how the pieces of **Biomedical Research Assistant** fit together as the project grows across the 8-week roadmap.

## Current Architecture (Week 1 — Day 1)

```text
+-------------------+      HTTP GET (JSON)      +-----------------------+
|  fetch_papers.py  | ------------------------> |  Europe PMC REST API  |
|  (Python/requests)| <------------------------ |  (/rest/search)       |
+-------------------+   20 lite paper records   +-----------------------+
          |
          v
  Terminal Output
  (First 5 papers:
   title + pubYear)
```

### Components
- **`fetch_papers.py`**: Single-responsibility ingestion script. Sends a parameterized GET request to Europe PMC, validates the HTTP response, extracts the `resultList.result` array, and prints a summary of the first 5 papers.

### Key Design Decisions (Day 1)
- **Isolated environment (`.venv` + `requirements.txt`):** Keeps dependencies minimal (`requests` only) and reproducible across machines.
- **Flat root layout:** Kept `fetch_papers.py` at the project root for Day 1 simplicity; planned to refactor into a `src/` package in Week 2+ as cleaning and EDA modules are added.
- **Europe PMC `resultType=lite`:** Returns compact metadata (`title`, `pubYear`, authors, journal) quickly without downloading full abstracts until needed in later stages.

## Planned Evolution
| Stage | Planned Additions |
| :--- | :--- |
| **Week 1–2** | `src/` package, Pandas cleaning pipeline, saved datasets, EDA & trend plots |
| **Week 3–4** | SQLite schema & loader, analytical SQL queries (joins/CTEs), ML/analytics module |
| **Week 5–7** | Document chunking, retrieval/RAG pipeline with citations, uncertainty handling, deployment |
