# Architecture Overview

This document tracks how the pieces of **Biomedical Research Assistant** fit together as the project grows across the 8-week roadmap.

## Current Architecture (Week 2 — Day 5)

```text
+-----------------------+   10 yearly HTTP GETs   +-----------------------+
|  src/fetch_papers.py  | ----------------------> |  Europe PMC REST API  |
|  (Python/requests)    | <---------------------- |  (/rest/search)       |
+-----------------------+  300 sample papers +    +-----------------------+
          |                global yearly hitCounts
          v  (UTF-8 JSON, gitignored)
+--------------------------------------------+
| data/raw/alzheimers_papers.json            |
| data/raw/yearly_publication_counts.json    |
+--------------------------------------------+
          |
          +--------------------------------+
          v                                v
+-----------------------+        +-----------------------+
| src/inspect_papers.py |        |  src/clean_papers.py  |
| (Pandas QC audit)     |        | (Pandas cleaning)     |
+-----------------------+        +-----------------------+
          |                                |
          v                                v  (UTF-8 CSV, gitignored)
   Terminal QC Report      +-------------------------------------------+
                           | data/processed/alzheimers_papers_clean.csv|
                           +-------------------------------------------+
                                           |
                                           v  (+ yearly_publication_counts.json)
                                 +-----------------------+
                                 |   src/eda_papers.py   | --> Terminal EDA Summary
                                 |  (Pandas/Matplotlib)  | --> docs/figures/*.png
                                 +-----------------------+     (committed to Git)
```

### Components (`src/` Package)
- **`src/fetch_papers.py`**: Multi-year ingestion module. Queries Europe PMC year-by-year from **2016–2025** (`("Alzheimer's disease") AND PUB_YEAR:<year>`), collecting 30 sample papers per year (300 total) into `data/raw/alzheimers_papers.json` and true global yearly publication counts (`hitCount`) into `data/raw/yearly_publication_counts.json`.
- **`src/inspect_papers.py`**: Offline QC audit module. Loads raw JSON into a Pandas DataFrame with 6 core metadata fields (`pmid`, `title`, `pubYear`, `journalTitle`, `authorString`, `citedByCount`) and prints shape, dtypes, missing-value percentages, and a preview.
- **`src/clean_papers.py`**: Reproducible Pandas cleaning pipeline. Reuses `src.inspect_papers` helpers, standardizes column names to `snake_case`, trims whitespace, adds `has_pmid`, converts `pub_year` to nullable `Int64`, fills missing descriptive text with `"Unknown"`, deduplicates by non-null `pmid` and lowercase `title`, and exports `data/processed/alzheimers_papers_clean.csv`.
- **`src/eda_papers.py`**: Exploratory Data Analysis & visualization module. Prints 10-year global growth stats, multi-year citation stats, and top journals, and saves 2 Matplotlib PNG charts to `docs/figures/`.

### Key Design Decisions
- **Multi-year stratified fetch + global `hitCount`:** Fixes the Day 4 recency sampling bias by sampling evenly across 10 complete calendar years (2016–2025) while recording Europe PMC's exact global `hitCount` per year for an unbiased publication trend chart.
- **`src/` package layout (`python -m src.<module>`):** Organizes all pipeline modules under `src/` with clean package imports (`from src.inspect_papers import ...`).
- **Raw vs. Processed separation (`data/raw/` → `data/processed/`):** Keeps raw API JSON untouched while exporting a clean, analysis-ready CSV for EDA and future SQLite ingestion.
- **Preserve preprints (`has_pmid` + nullable `Int64`):** Keeps non-PubMed/preprint records instead of dropping them, using a boolean `has_pmid` flag and nullable `Int64` years.
- **Non-interactive Matplotlib (`Agg` backend) + `docs/figures/`:** Saves deterministic PNG charts without requiring a GUI window and commits the lightweight figures so they render directly in `README.md`.

## Planned Evolution
| Stage | Planned Additions |
| :--- | :--- |
| **Week 3–4** | SQLite schema & loader (`src/load_db.py`), analytical SQL queries (joins/CTEs), ML/analytics module |
| **Week 5–7** | Document chunking, retrieval/RAG pipeline with citations, uncertainty handling, deployment |
