"""Load saved Europe PMC raw JSON papers into Pandas and inspect metadata quality."""

import json
from pathlib import Path
import sys
from typing import Any

import pandas as pd

RAW_DATA_PATH = Path("data/raw/alzheimers_papers.json")
SELECTED_FIELDS = (
    "pmid",
    "title",
    "pubYear",
    "journalTitle",
    "authorString",
    "citedByCount",
)


def load_raw_papers(input_path: Path = RAW_DATA_PATH) -> list[dict[str, Any]]:
    """Load raw paper metadata dictionaries from a local JSON file."""
    with input_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_papers_dataframe(papers: list[dict[str, Any]]) -> pd.DataFrame:
    """Extract key biomedical metadata fields into a structured Pandas DataFrame.

    Missing keys in individual records are preserved as `None` (shown as `NaN` in
    Pandas) so we can audit data completeness explicitly.
    """
    records = [
        {field: paper.get(field) for field in SELECTED_FIELDS}
        for paper in papers
    ]
    return pd.DataFrame(records, columns=list(SELECTED_FIELDS))


def inspect_dataframe(df: pd.DataFrame) -> None:
    """Print row/column counts, data types, missing values, and a sample preview."""
    rows, cols = df.shape
    print(f"=== Dataset Shape ===\nRows: {rows}, Columns: {cols}\n")

    print("=== Column Data Types ===")
    print(df.dtypes.to_string())
    print()

    missing_counts = df.isna().sum()
    missing_pct = (df.isna().mean() * 100).round(1)
    missing_summary = pd.DataFrame(
        {"missing_count": missing_counts, "missing_pct": missing_pct}
    )
    print("=== Missing Values per Column ===")
    print(missing_summary.to_string())
    print()

    print("=== First 5 Rows (Selected Columns) ===")
    preview = df[["pmid", "pubYear", "citedByCount", "journalTitle", "title"]].head(5)
    print(preview.to_string(index=False, max_colwidth=50))


def main() -> None:
    """Load raw JSON papers and print a Day 2 Pandas inspection report."""
    try:
        papers = load_raw_papers(RAW_DATA_PATH)
    except FileNotFoundError:
        print(
            f"Raw data file not found at {RAW_DATA_PATH}. "
            "Run `python -m src.fetch_papers` first to download papers.",
            file=sys.stderr,
        )
        sys.exit(1)

    df = build_papers_dataframe(papers)
    inspect_dataframe(df)


if __name__ == "__main__":
    main()
