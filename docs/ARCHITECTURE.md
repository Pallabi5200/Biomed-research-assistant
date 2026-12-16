# Architecture Overview

This document tracks how the pieces of **Biomedical Research Assistant** fit together as the project grows across the 8-week roadmap.

## Current Architecture (Week 1 — Day 3)

```text
+-------------------+      HTTP GET (JSON)      +-----------------------+
|  fetch_papers.py  | ------------------------> |  Europe PMC REST API  |
|  (Python/requests)| <------------------------ |  (/rest/search)       |
+-------------------+   200 lite paper records  +-----------------------+
          |
          v  (UTF-8 JSON)
+-----------------------------------+
|  data/raw/alzheimers_papers.json  |   (untouched raw cache, gitignored)
+-----------------------------------+
          |
          +----------------------------+
          v                            v
+-------------------+        +-------------------+
| inspect_papers.py |        |  clean_papers.py  |  (reuses raw loader &
| (Pandas QC audit) |        | (Pandas cleaning) |   DataFrame builder)
+-------------------+        +-------------------+
          |                            |
          v                            v  (UTF-8 CSV)
   Terminal QC Report      +------------------------------------------+
   (shape, dtypes,         | data/processed/alzheimers_papers_clean.csv|
    missing values)        +------------------------------------------+
```

### Components
- **`fetch_papers.py`**: Ingestion script. Queries Europe PMC for 200 Alzheimer's papers (`resultType=lite`), saves the raw JSON locally to `data/raw/alzheimers_papers.json`, and previews the first 5 papers.
- **`inspect_papers.py`**: Offline QC audit script. Loads the saved raw JSON into a Pandas DataFrame with 6 core metadata fields (`pmid`, `title`, `pubYear`, `journalTitle`, `authorString`, `citedByCount`) and prints shape, column data types, missing-value counts, and a 5-row preview.
- **`clean_papers.py`**: Reproducible Pandas cleaning pipeline. Reuses `inspect_papers` helpers to load raw JSON, standardizes column names to `snake_case`, trims whitespace, adds a `has_pmid` flag, converts `pub_year` to nullable `Int64`, fills missing descriptive text with `"Unknown"`, deduplicates by non-null `pmid` and lowercase `title`, and exports `data/processed/alzheimers_papers_clean.csv`.

### Key Design Decisions
- **Isolated environment (`.venv` + `requirements.txt`):** Tracks minimal dependencies (`requests`, `pandas`) for reproducibility.
- **Raw vs. Processed separation (`data/raw/` → `data/processed/`):** Keeps raw API JSON untouched while exporting a clean, analysis-ready CSV for Week 2 EDA and Week 3 SQLite ingestion.
- **Preserve preprints (`has_pmid` + nullable `Int64`):** Keeps non-PubMed/preprint records instead of dropping them, using a boolean `has_pmid` flag and nullable `Int64` years for clean downstream filtering.
- **Gitignored `data/` folder:** Keeps downloaded and generated datasets out of version control; running the scripts reproduces both `raw/` and `processed/` cleanly.
- **Flat root layout (Week 1):** Kept the 3 Week 1 scripts at the root for simplicity; planned to refactor into `src/` in Week 2 when adding EDA and visualizations.

## Planned Evolution
| Stage | Planned Additions |
| :--- | :--- |
| **Week 2** | `src/` package refactor, EDA summary script/notebook, publication trend & journal visualizations |
| **Week 3–4** | SQLite schema & loader, analytical SQL queries (joins/CTEs), ML/analytics module |
| **Week 5–7** | Document chunking, retrieval/RAG pipeline with citations, uncertainty handling, deployment |
