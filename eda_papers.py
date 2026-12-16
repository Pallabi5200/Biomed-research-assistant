"""Run Exploratory Data Analysis (EDA) and generate publication charts with Matplotlib."""

from pathlib import Path
import sys

import matplotlib

# Use the non-interactive 'Agg' backend so charts save cleanly to PNG files
# without trying to open a desktop GUI window.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROCESSED_DATA_PATH = Path("data/processed/alzheimers_papers_clean.csv")
FIGURES_DIR = Path("docs/figures")
TOP_JOURNALS_LIMIT = 10


def load_cleaned_papers(input_path: Path = PROCESSED_DATA_PATH) -> pd.DataFrame:
    """Load the cleaned Alzheimer's papers CSV with consistent column types."""
    df = pd.read_csv(input_path, dtype={"pmid": "string"})
    df["pub_year"] = pd.to_numeric(df["pub_year"], errors="coerce").astype("Int64")
    return df


def print_eda_summary(df: pd.DataFrame) -> None:
    """Print key exploratory statistics for the cleaned Alzheimer's dataset."""
    total_papers = len(df)
    pubmed_count = int(df["has_pmid"].sum())
    non_pubmed_count = total_papers - pubmed_count

    print("=== Dataset Overview ===")
    print(f"Total unique papers: {total_papers}")
    print(f"With PMID: {pubmed_count} | Without PMID (e.g., preprints): {non_pubmed_count}\n")

    valid_years = df["pub_year"].dropna()
    missing_years = int(df["pub_year"].isna().sum())
    print("=== Publication Year Distribution ===")
    if not valid_years.empty:
        print(f"Year range: {int(valid_years.min())} – {int(valid_years.max())} (missing: {missing_years})")
        year_counts = valid_years.value_counts().sort_index()
        print(year_counts.to_string())
    else:
        print("No valid publication years available.")
    print()

    print("=== Citation Count Summary ===")
    citations = df["cited_by_count"]
    print(
        f"Min: {citations.min()} | Median: {citations.median():.1f} | "
        f"Mean: {citations.mean():.2f} | Max: {citations.max()}\n"
    )

    known_journals = df.loc[df["journal_title"] != "Unknown", "journal_title"]
    unknown_journal_count = int((df["journal_title"] == "Unknown").sum())
    print(f"=== Top {TOP_JOURNALS_LIMIT} Journals (excluding {unknown_journal_count} 'Unknown') ===")
    print(known_journals.value_counts().head(TOP_JOURNALS_LIMIT).to_string())
    print()


def plot_publications_by_year(df: pd.DataFrame, output_path: Path) -> Path:
    """Save a bar chart showing Alzheimer's paper counts per publication year."""
    year_counts = df["pub_year"].dropna().value_counts().sort_index()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    years_labels = [str(int(year)) for year in year_counts.index]
    bars = ax.bar(years_labels, year_counts.values, color="#2B6CB0", edgecolor="#1A365D")

    ax.set_title("Alzheimer's Disease Papers by Publication Year (Europe PMC Sample)", fontsize=12, pad=12)
    ax.set_xlabel("Publication Year")
    ax.set_ylabel("Number of Papers")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    # Add exact paper counts above each bar for quick reading.
    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"{int(height)}",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax.set_ylim(0, max(year_counts.values) * 1.15 if len(year_counts) else 1)
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def plot_top_journals(
    df: pd.DataFrame, output_path: Path, top_n: int = TOP_JOURNALS_LIMIT
) -> Path:
    """Save a horizontal bar chart of the top publishing journals."""
    known_journals = df.loc[df["journal_title"] != "Unknown", "journal_title"]
    # Reverse order so the #1 journal appears at the top of the horizontal bar chart.
    top_journals = known_journals.value_counts().head(top_n).iloc[::-1]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(top_journals.index, top_journals.values, color="#2F855A", edgecolor="#1C4532")

    ax.set_title(f"Top {top_n} Journals Publishing Alzheimer's Research (Europe PMC Sample)", fontsize=12, pad=12)
    ax.set_xlabel("Number of Papers")
    ax.set_ylabel("Journal")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    for bar in bars:
        width = bar.get_width()
        ax.annotate(
            f"{int(width)}",
            xy=(width, bar.get_y() + bar.get_height() / 2),
            xytext=(4, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=9,
        )

    ax.set_xlim(0, max(top_journals.values) * 1.15 if len(top_journals) else 1)
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def main() -> None:
    """Load cleaned papers, print EDA stats, and save publication & journal charts."""
    try:
        df = load_cleaned_papers(PROCESSED_DATA_PATH)
    except FileNotFoundError:
        print(
            f"Cleaned data file not found at {PROCESSED_DATA_PATH}. "
            "Run `clean_papers.py` first to generate it.",
            file=sys.stderr,
        )
        sys.exit(1)

    print_eda_summary(df)

    year_chart = plot_publications_by_year(df, FIGURES_DIR / "publications_by_year.png")
    journal_chart = plot_top_journals(df, FIGURES_DIR / "top_journals.png", top_n=TOP_JOURNALS_LIMIT)

    print("=== Saved Charts ===")
    print(f"- {year_chart}")
    print(f"- {journal_chart}")


if __name__ == "__main__":
    main()
