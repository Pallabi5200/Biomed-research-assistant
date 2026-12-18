# AGENTS.md — Biomedical Research Assistant (`biomed-research-assistant`)

## Project Overview
- **Topic:** Alzheimer's disease biomedical literature
- **Data Source:** Europe PMC REST API (`https://www.ebi.ac.uk/europepmc/webservices/rest/search`) — free, no API key required
- **Current Stage:** Week 6, Day 9 (2-tab Streamlit web app for the Biomedical RAG Assistant + Trends Dashboard)

## Tech Stack (Current)
- **Language:** Python 3.14 (local virtual environment in `.venv/`)
- **Dependencies:** `requests`, `pandas`, `matplotlib`, `scikit-learn`, `streamlit` (tracked in `requirements.txt`), plus Python built-in `sqlite3`

## Common Commands (Windows PowerShell)
```powershell
# Create virtual environment and install dependencies
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Fetch 2016–2025 Alzheimer's papers (30/year) + global yearly counts to data/raw/
.\.venv\Scripts\python.exe -m src.fetch_papers

# Load raw JSON into Pandas and inspect columns, types, and missing values
.\.venv\Scripts\python.exe -m src.inspect_papers

# Clean metadata with Pandas and save processed CSV to data/processed/
.\.venv\Scripts\python.exe -m src.clean_papers

# Run EDA summary and generate updated 10-year charts in docs/figures/
.\.venv\Scripts\python.exe -m src.eda_papers

# Build and populate the normalized SQLite database (data/biomed.db)
.\.venv\Scripts\python.exe -m src.load_db

# Run analytical SQL queries (JOINs, GROUP BY, CTEs) against data/biomed.db
.\.venv\Scripts\python.exe -m src.query_db

# Discover Alzheimer's research themes using TF-IDF + K-Means and save chart
.\.venv\Scripts\python.exe -m src.analyze_topics

# Fetch 100 Alzheimer's papers with full abstracts (resultType=core) for RAG
.\.venv\Scripts\python.exe -m src.fetch_abstracts

# Run the Biomedical RAG Assistant (demo questions or pass your own question)
.\.venv\Scripts\python.exe -m src.rag_assistant

# Launch the interactive Streamlit web app locally
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Collaboration & Documentation Rules
The user is the decision-maker and architect; the AI assistant is the coding partner.

1. **Decision-first workflow:** Before implementing a feature, adding a package, or changing architecture, briefly present options and trade-offs and wait for approval.
2. **Keep changes small and modular:** Write clean, well-structured Python files rather than massive scripts. Do not jump ahead to future weeks (no RAG, databases, or web frameworks until scheduled).
3. **Explain as you build:** After writing or editing code, provide a short, plain-English walkthrough of *what* the code does and *why* it was structured that way so the user can explain it in interviews.
4. **Readable documentation:** Add clear docstrings and comments for non-obvious logic, and keep `docs/ARCHITECTURE.md` up to date as components are added.
5. **Verify before finishing:** Always run the script or relevant checks to confirm the code works before handing it back.
