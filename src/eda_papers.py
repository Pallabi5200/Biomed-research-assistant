"""Run Exploratory Data Analysis (EDA) and generate publication charts with Matplotlib."""

import json
from pathlib import Path
import sys

import matplotlib

# Use the non-interactive 'Agg' backend so charts save cleanly to PNG files
# without trying to open a desktop GUI window.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROCESSED_DATA_PATH = Path("data/processed/alzheimers_papers_clean.csv")
YEARLY_COUNTS_PATH = Path("data/raw/yearly_publication_counts.json")
FIGURES_DIR = Path("docs/figures")
TOP_JOURNALS_LIMIT = 10


def load_cleaned_papers(input_path: Path = PROCESSED_DATA_PATH) -> pd.DataFrame:
    """Load the cleaned Alzheimer's papers CSV with consistent column types."""
    df = pd.read_csv(input_path, dtype={"pmid": "string"})
    df["pub_year"] = pd.to_numeric(df["pub_year"], errors="coerce").astype("Int64")
    return df


def load_yearly_counts(input_path: Path = YEARLY_COUNTS_PATH) -> pd.Series:
    """Load global yearly Europe PMC publication counts as a sorted Pandas Series."""
    with input_path.open("r", encoding="utf-8") as file:
        raw_counts: dict[str, int] = json.load(file)
    series = pd.Series({int(year): int(count) for year, count in raw_counts.items()})
    return series.sort_index()


def print_eda_summary(df: pd.DataFrame, yearly_counts: pd.Series) -> None:
    """Print key exploratory statistics for the multi-year Alzheimer's dataset."""
    total_papers = len(df)
    pubmed_count = int(df["has_pmid"].sum())
    non_pubmed_count = total_papers - pubmed_count

    print("=== Sampled Dataset Overview ===")
    print(f"Total unique sampled papers: {total_papers}")
    print(f"With PMID: {pubmed_count} | Without PMID (e.g., preprints): {non_pubmed_count}\n")

    print("=== Global Europe PMC Alzheimer's Publications (by Year) ===")
    print(yearly_counts.to_string())
    if len(yearly_counts) >= 2 and yearly_counts.iloc[0] > 0:
        start_yr, end_yr = yearly_counts.index[0], yearly_counts.index[-1]
        growth_pct = ((yearly_counts.iloc[-1] - yearly_counts.iloc[0]) / yearly_counts.iloc[0]) * 100
        print(f"10-year change ({start_yr} → {end_yr}): {growth_pct:+.1f}%\n")
    else:
        print()

    print("=== Sampled Citation Count Summary ===")
    citations = df["cited_by_count"]
    print(
        f"Min: {citations.min()} | Median: {citations.median():.1f} | "
        f"Mean: {citations.mean():.2f} | Max: {citations.max()}\n"
    )

    known_journals = df.loc[df["journal_title"] != "Unknown", "journal_title"]
    unknown_journal_count = int((df["journal_title"] == "Unknown").sum())
    print(f"=== Top {TOP_JOURNALS_LIMIT} Journals in Sample (excluding {unknown_journal_count} 'Unknown') ===")
    print(known_journals.value_counts().head(TOP_JOURNALS_LIMIT).to_string())
    print()


def plot_publications_by_year(yearly_counts: pd.Series, output_path: Path) -> Path:
    """Save a bar chart showing true global Alzheimer's publication volume per year."""
    fig, ax = plt.subplots(figsize=(9, 4.8))
    years_labels = [str(year) for year in yearly_counts.index]
    bars = ax.bar(years_labels, yearly_counts.values, color="#2B6CB0", edgecolor="#1A365D")

    start_yr, end_yr = yearly_counts.index[0], yearly_counts.index[-1]
    ax.set_title(
        f"Alzheimer's Disease Publications per Year in Europe PMC ({start_yr}–{end_yr})",
        fontsize=12,
        pad=12,
    )
    ax.set_xlabel("Publication Year")
    ax.set_ylabel("Total Indexed Papers")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"{int(height):,}",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    ax.set_ylim(0, max(yearly_counts.values) * 1.15 if len(yearly_counts) else 1)
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def plot_top_journals(
    df: pd.DataFrame, output_path: Path, top_n: int = TOP_JOURNALS_LIMIT
) -> Path:
    """Save a horizontal bar chart of the top publishing journals in the 10-year sample."""
    known_journals = df.loc[df["journal_title"] != "Unknown", "journal_title"]
    # Reverse order so the #1 journal appears at the top of the horizontal bar chart.
    top_journals = known_journals.value_counts().head(top_n).iloc[::-1]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(top_journals.index, top_journals.values, color="#2F855A", edgecolor="#1C4532")

    ax.set_title(
        f"Top {top_n} Journals Publishing Alzheimer's Research (2016–2025 Sample)",
        fontsize=12,
        pad=12,
    )
    ax.set_xlabel("Number of Sampled Papers")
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
    """Load cleaned papers & yearly counts, print EDA stats, and save updated charts."""
    try:
        df = load_cleaned_papers(PROCESSED_DATA_PATH)
        yearly_counts = load_yearly_counts(YEARLY_COUNTS_PATH)
    except FileNotFoundError as exc:
        print(
            f"Required data file not found: {exc.filename}. "
            "Run `python -m src.fetch_papers` and `python -m src.clean_papers` first.",
            file=sys.stderr,
        )
        sys.exit(1)

    print_eda_summary(df, yearly_counts)

    year_chart = plot_publications_by_year(yearly_counts, FIGURES_DIR / "publications_by_year.png")
    journal_chart = plot_top_journals(df, FIGURES_DIR / "top_journals.png", top_n=TOP_JOURNALS_LIMIT)

    print("=== Saved Charts ===")
    print(f"- {year_chart}")
    print(f"- {journal_chart}")


if __name__ == "__main__":
    main()
