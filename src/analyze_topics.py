"""Discover Alzheimer's research themes from SQLite titles using TF-IDF and K-Means."""

from pathlib import Path
import sqlite3
import sys
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer

from src.load_db import DB_PATH

NUM_CLUSTERS = 5
TOP_KEYWORDS_PER_CLUSTER = 5
RANDOM_STATE = 42
THEME_CHART_PATH = Path("docs/figures/research_themes.png")

# Remove generic query words that appear in nearly every title so specific
# biological themes (e.g., trials, biomarkers, tau, genetics) stand out.
CUSTOM_STOP_WORDS = {
    "alzheimer",
    "alzheimers",
    "disease",
    "diseases",
    "study",
    "review",
    "based",
    "using",
    "new",
    "role",
}
DOMAIN_STOP_WORDS = sorted(ENGLISH_STOP_WORDS.union(CUSTOM_STOP_WORDS))


def load_papers_from_db(db_path: Path = DB_PATH) -> pd.DataFrame:
    """Load paper titles, years, citations, and journal names from SQLite."""
    sql = """
    SELECT
        p.paper_id,
        p.pub_year,
        p.cited_by_count,
        j.journal_title,
        p.title
    FROM papers AS p
    INNER JOIN journals AS j
        ON p.journal_id = j.journal_id
    ORDER BY p.paper_id ASC;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)


def cluster_paper_titles(
    df: pd.DataFrame, n_clusters: int = NUM_CLUSTERS
) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """Vectorize paper titles with TF-IDF and group them into `n_clusters` themes.

    Returns:
        A tuple of `(clustered_df, cluster_summaries)` sorted from largest
        theme to smallest.
    """
    # Convert text titles into numerical TF-IDF weights (single words + 2-word phrases).
    vectorizer = TfidfVectorizer(
        stop_words=DOMAIN_STOP_WORDS,
        max_features=500,
        ngram_range=(1, 2),
        min_df=2,
    )
    tfidf_matrix = vectorizer.fit_transform(df["title"])
    feature_names = vectorizer.get_feature_names_out()

    # Group similar TF-IDF vectors into `n_clusters` research themes reproducibly.
    kmeans = KMeans(n_clusters=n_clusters, random_state=RANDOM_STATE, n_init=10)
    clustered_df = df.copy()
    clustered_df["cluster_id"] = kmeans.fit_predict(tfidf_matrix)

    summaries: list[dict[str, Any]] = []
    for cluster_id in range(n_clusters):
        # Find the top TF-IDF terms with the highest weight at this cluster's center.
        centroid = kmeans.cluster_centers_[cluster_id]
        top_term_indices = centroid.argsort()[::-1][:TOP_KEYWORDS_PER_CLUSTER]
        top_keywords = [str(feature_names[idx]) for idx in top_term_indices]

        subset = clustered_df.loc[clustered_df["cluster_id"] == cluster_id]
        sample_titles = subset.sort_values("cited_by_count", ascending=False)["title"].head(2).tolist()

        summaries.append(
            {
                "cluster_id": cluster_id,
                "paper_count": len(subset),
                "avg_citations": round(float(subset["cited_by_count"].mean()), 1),
                "keywords": top_keywords,
                "label": ", ".join(top_keywords[:4]),
                "sample_titles": sample_titles,
            }
        )

    summaries.sort(key=lambda item: item["paper_count"], reverse=True)
    return clustered_df, summaries


def print_topic_report(summaries: list[dict[str, Any]], total_papers: int) -> None:
    """Print each discovered Alzheimer's research theme, its keywords, and sample papers."""
    print(f"=== Discovered {len(summaries)} Alzheimer's Research Themes ({total_papers} Papers) ===\n")
    for rank, item in enumerate(summaries, start=1):
        share_pct = (item["paper_count"] / total_papers) * 100
        keywords_str = ", ".join(item["keywords"])
        print(
            f"Theme {rank}: [{item['paper_count']} papers | {share_pct:.1f}% | "
            f"avg citations: {item['avg_citations']}]"
        )
        print(f"  Top keywords: {keywords_str}")
        for title in item["sample_titles"]:
            print(f"  - {title}")
        print()


def plot_research_themes(
    summaries: list[dict[str, Any]], output_path: Path = THEME_CHART_PATH
) -> Path:
    """Save a horizontal bar chart showing paper counts per discovered research theme."""
    # Reverse so the largest research theme appears at the top of the chart.
    ordered = list(reversed(summaries))
    labels = [f"Theme ({item['label']})" for item in ordered]
    counts = [item["paper_count"] for item in ordered]

    fig, ax = plt.subplots(figsize=(10, 4.8))
    bars = ax.barh(labels, counts, color="#6B46C1", edgecolor="#44337A")

    ax.set_title(
        "Alzheimer's Research Themes Discovered via TF-IDF + K-Means (2016–2025 Sample)",
        fontsize=11.5,
        pad=12,
    )
    ax.set_xlabel("Number of Papers in Theme")
    ax.set_ylabel("Top Cluster Keywords")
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

    ax.set_xlim(0, max(counts) * 1.15 if counts else 1)
    fig.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def main(db_path: Path = DB_PATH) -> None:
    """Load papers from SQLite, cluster titles with TF-IDF + K-Means, and save chart."""
    if not db_path.exists():
        print(
            f"SQLite database not found at {db_path}. "
            "Run `python -m src.load_db` first to build it.",
            file=sys.stderr,
        )
        sys.exit(1)

    df = load_papers_from_db(db_path)
    _, summaries = cluster_paper_titles(df, n_clusters=NUM_CLUSTERS)
    print_topic_report(summaries, total_papers=len(df))

    saved_chart = plot_research_themes(summaries, output_path=THEME_CHART_PATH)
    print(f"Saved theme chart to {saved_chart}")


if __name__ == "__main__":
    main()
