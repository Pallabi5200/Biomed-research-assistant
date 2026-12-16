# Biomedical Research Assistant (`biomed-research-assistant`)

An end-to-end portfolio project exploring **Alzheimer's disease** research literature using the public [Europe PMC REST API](https://europepmc.org/RestfulWebService) (free, no API key required).

## 8-Week Roadmap
- **Weeks 1–2 (Current):** Fetch paper metadata via REST API, clean and structure it with Pandas, and run exploratory data analysis (EDA) + publication trend visualizations.
- **Weeks 3–4:** Persist structured metadata in SQLite (practicing SQL joins and CTEs) and build a lightweight ML/analytics component.
- **Weeks 5–7:** Evolve the project into a deployed Biomedical RAG Assistant that retrieves public research documents, cites sources, and acknowledges uncertainty.

### Week 2 Goal
Build a reproducible data pipeline that fetches Alzheimer's publication metadata from Europe PMC, cleans missing/nested fields with Pandas, and produces clear EDA charts showing publication trends over time.

### Day 1 "Done When" Criteria
- [x] `AGENTS.md` created with stack, commands, and collaboration rules.
- [x] Git initialized with a Python `.gitignore`, `requirements.txt`, `README.md`, and `docs/ARCHITECTURE.md`.
- [x] `fetch_papers.py` queries Europe PMC for 20 Alzheimer's papers, parses the JSON response, and prints the `title` and `pubYear` of the first 5 papers.
- [x] Script verified live in the terminal and initial commit pushed to GitHub.

### Day 2 "Done When" Criteria
- [x] `fetch_papers.py` expanded to fetch 200 Alzheimer's papers and save raw JSON to `data/raw/alzheimers_papers.json` (gitignored).
- [x] `pandas` added to `requirements.txt` and `inspect_papers.py` created to extract 6 core metadata fields (`pmid`, `title`, `pubYear`, `journalTitle`, `authorString`, `citedByCount`) and report shape, dtypes, and missing values.
- [x] `docs/ARCHITECTURE.md` updated for the Day 2 flow.

### Day 3 "Done When" Criteria
- [x] `clean_papers.py` standardizes columns to `snake_case`, trims whitespace, converts `pub_year` to nullable `Int64`, adds `has_pmid`, fills missing journal/author with `"Unknown"`, and deduplicates by non-null `pmid` and lowercase `title`.
- [x] Cleaned dataset exported to `data/processed/alzheimers_papers_clean.csv` (gitignored) with a before-vs-after cleaning report.
- [x] `docs/ARCHITECTURE.md`, `AGENTS.md`, and `README.md` updated for the Day 3 pipeline.

### Day 4 "Done When" Criteria
- [x] `matplotlib` added to `requirements.txt` and `eda_papers.py` created to compute summary statistics (years, citations, top journals, PubMed coverage).
- [x] Two portfolio-ready PNG charts saved to `docs/figures/` and embedded below.
- [x] `docs/ARCHITECTURE.md`, `AGENTS.md`, and `README.md` updated for Day 4.

## Exploratory Visualizations (Day 4)
![Alzheimer's Publications by Year](docs/figures/publications_by_year.png)
![Top 10 Journals Publishing Alzheimer's Research](docs/figures/top_journals.png)

## Project Structure
```text
biomed-research-assistant/
├── AGENTS.md              # Project stack, commands, and collaboration rules
├── README.md              # Project overview, roadmap, and setup instructions
├── requirements.txt       # Python dependencies (requests, pandas, matplotlib)
├── fetch_papers.py        # Queries Europe PMC REST API and saves raw JSON to data/raw/
├── inspect_papers.py      # Loads saved JSON into Pandas and audits metadata quality
├── clean_papers.py        # Cleans raw metadata and exports data/processed/ CSV
├── eda_papers.py          # Runs EDA summary and saves Matplotlib charts to docs/figures/
└── docs/
    ├── ARCHITECTURE.md    # Living architecture overview and design decisions
    └── figures/           # Generated EDA charts embedded in README.md
```

## Quick Start (Windows PowerShell)
```powershell
# 1. Create and populate the virtual environment
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Fetch 200 Alzheimer's papers from Europe PMC and save raw JSON locally
.\.venv\Scripts\python.exe fetch_papers.py

# 3. Load saved JSON into Pandas and inspect metadata quality
.\.venv\Scripts\python.exe inspect_papers.py

# 4. Clean metadata and export processed CSV to data/processed/
.\.venv\Scripts\python.exe clean_papers.py

# 5. Run EDA summary and generate charts in docs/figures/
.\.venv\Scripts\python.exe eda_papers.py
```
