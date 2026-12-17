# Architecture Overview

This document tracks how the pieces of **Biomedical Research Assistant** fit together as the project grows across the 8-week roadmap.

## Current Architecture (Week 4 — Day 7)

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
                                   |                         |
                 (+ yearly counts) v                         v (+ yearly counts)
                        +---------------------+    +--------------------+
                        |  src/eda_papers.py  |    |   src/load_db.py   |
                        | (Pandas/Matplotlib) |    |  (Python/sqlite3)  |
                        +---------------------+    +--------------------+
                           |               |                 |
                           v               v                 v (normalized SQLite DB)
                  Terminal EDA      docs/figures/     +---------------+
                    Summary          (*.png in Git)   | data/biomed.db| (gitignored)
                                           ^          +---------------+
                                           |                 |
                                           |      +----------+----------+
                                           |      v                     v
                                           | +-----------------+  +-----------------------+
                                           | | src/query_db.py |  | src/analyze_topics.py |
                                           | |(SQL JOINs/CTEs) |  | (TF-IDF + K-Means ML) |
                                           | +-----------------+  +-----------------------+
                                           +----------------------------------+
                                                    research_themes.png
```

### Components (`src/` Package)
- **`src/fetch_papers.py`**: Multi-year ingestion module. Queries Europe PMC year-by-year from **2016–2025** (`30` sample papers/year) using a reusable `requests.Session()`, saving `data/raw/alzheimers_papers.json` and `data/raw/yearly_publication_counts.json`.
- **`src/inspect_papers.py`**: Offline QC audit module. Audits shape, dtypes, and missing values on raw JSON.
- **`src/clean_papers.py`**: Reproducible Pandas cleaning pipeline. Standardizes columns to `snake_case`, adds `has_pmid`, converts `pub_year` to nullable `Int64`, deduplicates by non-null `pmid` and lowercase `title`, and exports `data/processed/alzheimers_papers_clean.csv`.
- **`src/eda_papers.py`**: Exploratory Data Analysis & visualization module. Prints 10-year global growth & citation stats and saves 2 Matplotlib PNG charts (`publications_by_year.png`, `top_journals.png`) to `docs/figures/`.
- **`src/load_db.py`**: SQLite schema & loader module (Python built-in `sqlite3`). Creates 3 normalized tables (`journals`, `yearly_global_counts`, `papers`) with primary/foreign keys inside `data/biomed.db` using parameterized SQL (`?` placeholders).
- **`src/query_db.py`**: Analytical SQL query runner. Executes 3 queries against `data/biomed.db` demonstrating `INNER JOIN + GROUP BY + HAVING`, `CTE + LEFT JOIN`, and `CTE + ROW_NUMBER() OVER (PARTITION BY ...)`.
- **`src/analyze_topics.py`**: Unsupervised ML / Biomedical Text Analytics module (`scikit-learn`). Reads paper titles from `data/biomed.db`, filters domain stop words, vectorizes titles with **TF-IDF** (unigrams + bigrams), clusters papers into 5 themes using **K-Means**, prints top keywords and top-cited sample papers per theme, and saves `docs/figures/research_themes.png`.

### SQLite Relational Schema (`data/biomed.db`)
- **`journals`**: `journal_id` (PK), `journal_title` (UNIQUE)
- **`yearly_global_counts`**: `pub_year` (PK), `total_europe_pmc_hits`
- **`papers`**: `paper_id` (PK), `pmid` (UNIQUE, nullable), `title`, `pub_year`, `journal_id` (FK → `journals.journal_id`), `author_string`, `cited_by_count`, `has_pmid`

## Planned Evolution
| Stage | Planned Additions |
| :--- | :--- |
| **Week 5–7** | Document chunking, retrieval/RAG pipeline with citations, uncertainty handling, web deployment |
