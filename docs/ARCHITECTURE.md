# Architecture Overview

This document tracks how the pieces of **Biomedical Research Assistant** fit together as the project grows across the 8-week roadmap.

## Current Architecture (Week 1 — Day 4)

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
   Terminal QC Report      +-------------------------------------------+
                           | data/processed/alzheimers_papers_clean.csv|
                           +-------------------------------------------+
                                       |
                                       v
                             +-------------------+
                             |   eda_papers.py   |  --> Terminal EDA Summary
                             | (Pandas/Matplotlib|  --> docs/figures/*.png
                             +-------------------+      (committed to Git)
```

### Components
- **`fetch_papers.py`**: Ingestion script. Queries Europe PMC for 200 Alzheimer's papers (`resultType=lite`), saves the raw JSON locally to `data/raw/alzheimers_papers.json`, and previews the first 5 papers.
- **`inspect_papers.py`**: Offline QC audit script. Loads the saved raw JSON into a Pandas DataFrame with 6 core metadata fields (`pmid`, `title`, `pubYear`, `journalTitle`, `authorString`, `citedByCount`) and prints shape, column data types, missing-value counts, and a 5-row preview.
- **`clean_papers.py`**: Reproducible Pandas cleaning pipeline. Reuses `inspect_papers` helpers to load raw JSON, standardizes column names to `snake_case`, trims whitespace, adds a `has_pmid` flag, converts `pub_year` to nullable `Int64`, fills missing descriptive text with `"Unknown"`, deduplicates by non-null `pmid` and lowercase `title`, and exports `data/processed/alzheimers_papers_clean.csv`.
- **`eda_papers.py`**: Exploratory Data Analysis & visualization script. Loads the cleaned CSV, prints summary statistics (publication years, citations, top journals, PubMed coverage), and saves 2 Matplotlib charts to `docs/figures/`.

### Key Design Decisions
- **Isolated environment (`.venv` + `requirements.txt`):** Tracks minimal dependencies (`requests`, `pandas`, `matplotlib`) for reproducibility.
- **Raw vs. Processed separation (`data/raw/` → `data/processed/`):** Keeps raw API JSON untouched while exporting a clean, analysis-ready CSV for EDA and future SQLite ingestion.
- **Preserve preprints (`has_pmid` + nullable `Int64`):** Keeps non-PubMed/preprint records instead of dropping them, using a boolean `has_pmid` flag and nullable `Int64` years for clean downstream filtering.
- **Non-interactive Matplotlib (`Agg` backend) + `docs/figures/`:** Saves deterministic PNG charts without requiring a GUI window and commits the lightweight figures so they render directly in `README.md` on GitHub.
- **Gitignored `data/` folder:** Keeps downloaded and generated datasets out of version control; running the scripts reproduces both `raw/` and `processed/` cleanly.

## Planned Evolution
| Stage | Planned Additions |
| :--- | :--- |
| **Week 2** | `src/` package refactor, multi-year sampling/pagination for richer trend analysis |
| **Week 3–4** | SQLite schema & loader, analytical SQL queries (joins/CTEs), ML/analytics module |
| **Week 5–7** | Document chunking, retrieval/RAG pipeline with citations, uncertainty handling, deployment |
