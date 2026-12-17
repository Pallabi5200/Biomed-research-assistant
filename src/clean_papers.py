"""Clean raw Europe PMC Alzheimer's paper metadata and save a processed CSV."""

from pathlib import Path
import sys

import pandas as pd

from src.inspect_papers import RAW_DATA_PATH, build_papers_dataframe, load_raw_papers

PROCESSED_DATA_PATH = Path("data/processed/alzheimers_papers_clean.csv")

COLUMN_RENAME_MAP = {
    "pmid": "pmid",
    "title": "title",
    "pubYear": "pub_year",
    "journalTitle": "journal_title",
    "authorString": "author_string",
    "citedByCount": "cited_by_count",
}


def clean_papers_dataframe(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Standardize column names, fix types, handle missing values, and deduplicate.

    Returns:
        A tuple of `(cleaned_df, stats)` where `stats` tracks row counts before
        and after deduplication.
    """
    df = raw_df.rename(columns=COLUMN_RENAME_MAP).copy()
    rows_before = len(df)

    # 1. Clean whitespace on text columns and turn blank strings into missing values.
    for col in ("pmid", "title", "journal_title", "author_string"):
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)

    # 2. Preserve all papers (including preprints without a PMID) and flag PubMed records.
    df["has_pmid"] = df["pmid"].notna()

    # 3. Fill missing descriptive text fields with clear placeholders.
    df["title"] = df["title"].fillna("Untitled")
    df["journal_title"] = df["journal_title"].fillna("Unknown")
    df["author_string"] = df["author_string"].fillna("Unknown")

    # 4. Convert numeric columns safely:
    #    - `Int64` (capital I) is Pandas' nullable integer type, keeping whole years
    #      like 2026 alongside `<NA>` instead of converting years into floats (2026.0).
    df["pub_year"] = pd.to_numeric(df["pub_year"], errors="coerce").astype("Int64")
    df["cited_by_count"] = (
        pd.to_numeric(df["cited_by_count"], errors="coerce").fillna(0).astype("int64")
    )

    # 5. Deduplicate:
    #    First drop duplicate non-null PMIDs (never treating two missing PMIDs as duplicates),
    #    then drop duplicate titles (case-insensitive).
    keep_unique_pmid = df["pmid"].isna() | ~df["pmid"].duplicated(keep="first")
    df = df.loc[keep_unique_pmid].copy()

    normalized_titles = df["title"].str.lower()
    df = df.loc[~normalized_titles.duplicated(keep="first")].reset_index(drop=True)

    rows_after = len(df)
    stats = {
        "rows_before": rows_before,
        "rows_after": rows_after,
        "duplicates_removed": rows_before - rows_after,
    }
    return df, stats


def save_cleaned_csv(df: pd.DataFrame, output_path: Path = PROCESSED_DATA_PATH) -> Path:
    """Save the cleaned DataFrame to a UTF-8 CSV file (without Pandas row indices)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8")
    return output_path


def print_cleaning_report(df: pd.DataFrame, stats: dict[str, int], saved_path: Path) -> None:
    """Display a before-vs-after summary of the cleaning pipeline."""
    print(f"Saved cleaned dataset to {saved_path}\n")

    print("=== Deduplication Summary ===")
    print(f"Rows before cleaning: {stats['rows_before']}")
    print(f"Rows after cleaning:  {stats['rows_after']}")
    print(f"Duplicates removed:   {stats['duplicates_removed']}\n")

    print("=== Cleaned Column Data Types ===")
    print(df.dtypes.to_string())
    print()

    print("=== Missing Values After Cleaning ===")
    print(df.isna().sum().to_string())
    print()

    pubmed_count = int(df["has_pmid"].sum())
    non_pubmed_count = len(df) - pubmed_count
    print("=== PubMed ID Coverage ===")
    print(f"Has PMID: {pubmed_count} | No PMID (e.g., preprints): {non_pubmed_count}\n")

    print("=== First 5 Cleaned Rows ===")
    preview = df[["pmid", "has_pmid", "pub_year", "cited_by_count", "journal_title", "title"]].head(5)
    print(preview.to_string(index=False, max_colwidth=45))


def main() -> None:
    """Load raw JSON papers, clean them with Pandas, and export a processed CSV."""
    try:
        raw_papers = load_raw_papers(RAW_DATA_PATH)
    except FileNotFoundError:
        print(
            f"Raw data file not found at {RAW_DATA_PATH}. "
            "Run `python -m src.fetch_papers` first to download papers.",
            file=sys.stderr,
        )
        sys.exit(1)

    raw_df = build_papers_dataframe(raw_papers)
    cleaned_df, stats = clean_papers_dataframe(raw_df)
    saved_path = save_cleaned_csv(cleaned_df, PROCESSED_DATA_PATH)
    print_cleaning_report(cleaned_df, stats, saved_path)


if __name__ == "__main__":
    main()
