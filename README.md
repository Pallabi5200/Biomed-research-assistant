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

### Day 5 "Done When" Criteria
- [x] All 4 pipeline scripts refactored into a clean `src/` package (`python -m src.<module>`).
- [x] `src/fetch_papers.py` upgraded to query 10 complete calendar years (**2016–2025**, 30 sample papers/year) and save true global Europe PMC yearly `hitCount`s.
- [x] Full pipeline re-run end to end, refreshing `docs/figures/` with a true 10-year Alzheimer's publication trend chart and balanced 2016–2025 Top Journals chart.

### Day 6 "Done When" Criteria (Week 3 — SQLite & SQL)
- [x] `src/load_db.py` builds a normalized 3-table SQLite database (`journals`, `yearly_global_counts`, `papers`) at `data/biomed.db` with foreign keys and parameterized inserts.
- [x] `src/query_db.py` executes 3 analytical SQL queries (`INNER JOIN + GROUP BY + HAVING`, `CTE + LEFT JOIN`, and `CTE + ROW_NUMBER()`).
- [x] `docs/ARCHITECTURE.md`, `AGENTS.md`, and `README.md` updated for Day 6.

### Day 7 "Done When" Criteria (Week 4 — Unsupervised ML / Topic Clustering)
- [x] `scikit-learn` added to `requirements.txt` and `src/analyze_topics.py` created to read titles from `data/biomed.db`, vectorize with TF-IDF (with custom biomedical stop words), and cluster into 5 themes using K-Means.
- [x] Theme summary report verified live and `docs/figures/research_themes.png` embedded below.
- [x] `docs/ARCHITECTURE.md`, `AGENTS.md`, and `README.md` updated for Day 7.

### Day 8 "Done When" Criteria (Week 5 — Biomedical RAG Assistant Foundation)
- [x] `src/fetch_abstracts.py` queries Europe PMC with `resultType=core` + `HAS_ABSTRACT:y` to cache 100 Alzheimer's papers with full abstracts to `data/raw/alzheimers_abstracts.json`.
- [x] `src/rag_assistant.py` cleans HTML, splits abstracts into overlapping 120-word chunks, retrieves top passages using TF-IDF + cosine similarity, cites real sources (`PMID`, journal, year), and abstains when relevance falls below the confidence threshold.
- [x] Verified live with both an in-domain Alzheimer's question and an out-of-domain question.

### Day 9 "Done When" Criteria (Week 6 — Interactive Streamlit Web App)
- [x] `streamlit` added to `requirements.txt` and `app.py` built with 2 tabs: Interactive Biomedical RAG Assistant (with clickable PubMed links, sidebar sliders, and Uncertainty Guard) + Literature & ML Dashboard (displaying all 3 charts).
- [x] Cloud-ready loading with `@st.cache_resource` (uses local cache if present, or falls back to live Europe PMC API on Streamlit Community Cloud).

## Exploratory & ML Visualizations (2016–2025)
![Alzheimer's Publications by Year](docs/figures/publications_by_year.png)
![Top 10 Journals Publishing Alzheimer's Research](docs/figures/top_journals.png)
![Alzheimer's Research Themes (TF-IDF + K-Means)](docs/figures/research_themes.png)

## Project Structure
```text
biomed-research-assistant/
├── AGENTS.md              # Project stack, commands, and collaboration rules
├── README.md              # Project overview, roadmap, and setup instructions
├── requirements.txt       # Python dependencies (requests, pandas, matplotlib, scikit-learn, streamlit)
├── app.py                 # Interactive 2-tab Streamlit web app (RAG Q&A + Trends Dashboard)
├── src/
│   ├── __init__.py        # Marks src/ as a Python package
│   ├── fetch_papers.py    # Queries Europe PMC (2016–2025) and saves raw JSON + yearly counts
│   ├── inspect_papers.py  # Loads saved JSON into Pandas and audits metadata quality
│   ├── clean_papers.py    # Cleans raw metadata and exports data/processed/ CSV
│   ├── eda_papers.py      # Runs 10-year EDA summary and saves Matplotlib charts
│   ├── load_db.py         # Builds & populates normalized SQLite DB (data/biomed.db)
│   ├── query_db.py        # Runs analytical SQL queries (JOINs & CTEs) on SQLite
│   ├── analyze_topics.py  # Discovers 5 research themes via TF-IDF + K-Means clustering
│   ├── fetch_abstracts.py # Fetches 100 Alzheimer's papers with full abstracts (core)
│   └── rag_assistant.py   # Chunks abstracts, retrieves evidence, cites & handles uncertainty
└── docs/
    ├── ARCHITECTURE.md    # Living architecture overview and design decisions
    └── figures/           # Generated EDA charts embedded in README.md
```

## Quick Start (Windows PowerShell)
```powershell
# 1. Create and populate the virtual environment
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Fetch 2016–2025 Alzheimer's papers (30/year) + global yearly counts
.\.venv\Scripts\python.exe -m src.fetch_papers

# 3. Load saved JSON into Pandas and inspect metadata quality
.\.venv\Scripts\python.exe -m src.inspect_papers

# 4. Clean metadata and export processed CSV to data/processed/
.\.venv\Scripts\python.exe -m src.clean_papers

# 5. Run EDA summary and refresh 10-year charts in docs/figures/
.\.venv\Scripts\python.exe -m src.eda_papers

# 6. Build and populate the normalized SQLite database (data/biomed.db)
.\.venv\Scripts\python.exe -m src.load_db

# 7. Run analytical SQL queries (JOINs & CTEs) against SQLite
.\.venv\Scripts\python.exe -m src.query_db

# 8. Discover Alzheimer's research themes via TF-IDF + K-Means clustering
.\.venv\Scripts\python.exe -m src.analyze_topics

# 9. Fetch 100 Alzheimer's papers with full abstracts (resultType=core)
.\.venv\Scripts\python.exe -m src.fetch_abstracts

# 10. Run the Biomedical RAG Assistant (or pass a custom question in quotes)
.\.venv\Scripts\python.exe -m src.rag_assistant

# 11. Launch the interactive Streamlit web app in your browser
.\.venv\Scripts\python.exe -m streamlit run app.py
```
