# AGENTS.md — Biomedical Research Assistant (`biomed-research-assistant`)

## Project Overview
- **Topic:** Alzheimer's disease biomedical literature
- **Data Source:** Europe PMC REST API (`https://www.ebi.ac.uk/europepmc/webservices/rest/search`) — free, no API key required
- **Current Stage:** Week 1, Day 4 (raw JSON caching + Pandas inspection/cleaning + EDA & Matplotlib visualizations)

## Tech Stack (Current)
- **Language:** Python 3.14 (local virtual environment in `.venv/`)
- **Dependencies:** `requests`, `pandas`, `matplotlib` (tracked in `requirements.txt`)

## Common Commands (Windows PowerShell)
```powershell
# Create virtual environment and install dependencies
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Fetch 200 Alzheimer's papers and save raw JSON to data/raw/
.\.venv\Scripts\python.exe fetch_papers.py

# Load raw JSON into Pandas and inspect columns, types, and missing values
.\.venv\Scripts\python.exe inspect_papers.py

# Clean metadata with Pandas and save processed CSV to data/processed/
.\.venv\Scripts\python.exe clean_papers.py

# Run EDA summary and generate charts in docs/figures/
.\.venv\Scripts\python.exe eda_papers.py
```

## Collaboration & Documentation Rules
The user is the decision-maker and architect; the AI assistant is the coding partner.

1. **Decision-first workflow:** Before implementing a feature, adding a package, or changing architecture, briefly present options and trade-offs and wait for approval.
2. **Keep changes small and modular:** Write clean, well-structured Python files rather than massive scripts. Do not jump ahead to future weeks (no RAG, databases, or web frameworks until scheduled).
3. **Explain as you build:** After writing or editing code, provide a short, plain-English walkthrough of *what* the code does and *why* it was structured that way so the user can explain it in interviews.
4. **Readable documentation:** Add clear docstrings and comments for non-obvious logic, and keep `docs/ARCHITECTURE.md` up to date as components are added.
5. **Verify before finishing:** Always run the script or relevant checks to confirm the code works before handing it back.
