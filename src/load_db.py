"""Create a normalized SQLite database and load cleaned Alzheimer's paper metadata."""

from pathlib import Path
import sqlite3
import sys

import pandas as pd

from src.eda_papers import (
    PROCESSED_DATA_PATH,
    YEARLY_COUNTS_PATH,
    load_cleaned_papers,
    load_yearly_counts,
)

DB_PATH = Path("data/biomed.db")


def create_schema(conn: sqlite3.Connection) -> None:
    """Create the 3 normalized tables (`journals`, `yearly_global_counts`, `papers`).

    Dropping and recreating tables makes this loader idempotent: you can safely
    re-run `python -m src.load_db` after refreshing your data without duplicate rows.
    """
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(
        """
        DROP TABLE IF EXISTS papers;
        DROP TABLE IF EXISTS journals;
        DROP TABLE IF EXISTS yearly_global_counts;

        CREATE TABLE journals (
            journal_id INTEGER PRIMARY KEY AUTOINCREMENT,
            journal_title TEXT NOT NULL UNIQUE
        );

        CREATE TABLE yearly_global_counts (
            pub_year INTEGER PRIMARY KEY,
            total_europe_pmc_hits INTEGER NOT NULL
        );

        CREATE TABLE papers (
            paper_id INTEGER PRIMARY KEY AUTOINCREMENT,
            pmid TEXT UNIQUE,
            title TEXT NOT NULL,
            pub_year INTEGER,
            journal_id INTEGER NOT NULL,
            author_string TEXT NOT NULL,
            cited_by_count INTEGER NOT NULL,
            has_pmid INTEGER NOT NULL,
            FOREIGN KEY (journal_id) REFERENCES journals (journal_id)
        );
        """
    )


def load_database(
    conn: sqlite3.Connection, df: pd.DataFrame, yearly_counts: pd.Series
) -> dict[str, int]:
    """Populate `journals`, `yearly_global_counts`, and `papers` using parameterized SQL."""
    # 1. Insert unique journal titles first so we get their generated `journal_id` keys.
    unique_journals = sorted(df["journal_title"].dropna().unique().tolist())
    conn.executemany(
        "INSERT INTO journals (journal_title) VALUES (?);",
        [(title,) for title in unique_journals],
    )

    # Build a lookup dict: {"Alzheimers Dement": 1, ...} for the foreign key in `papers`.
    cursor = conn.execute("SELECT journal_id, journal_title FROM journals;")
    journal_id_map = {title: jid for jid, title in cursor.fetchall()}

    # 2. Insert global yearly Europe PMC counts (2016–2025).
    yearly_rows = [(int(year), int(count)) for year, count in yearly_counts.items()]
    conn.executemany(
        "INSERT INTO yearly_global_counts (pub_year, total_europe_pmc_hits) VALUES (?, ?);",
        yearly_rows,
    )

    # 3. Insert cleaned papers, converting Pandas `<NA>` to Python `None` (SQL `NULL`).
    paper_rows = []
    for row in df.itertuples(index=False):
        pmid_val = None if pd.isna(row.pmid) else str(row.pmid)
        year_val = None if pd.isna(row.pub_year) else int(row.pub_year)
        paper_rows.append(
            (
                pmid_val,
                str(row.title),
                year_val,
                journal_id_map[str(row.journal_title)],
                str(row.author_string),
                int(row.cited_by_count),
                int(bool(row.has_pmid)),
            )
        )

    conn.executemany(
        """
        INSERT INTO papers (
            pmid, title, pub_year, journal_id, author_string, cited_by_count, has_pmid
        ) VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        paper_rows,
    )
    conn.commit()

    return {
        "journals": len(unique_journals),
        "yearly_global_counts": len(yearly_rows),
        "papers": len(paper_rows),
    }


def main() -> None:
    """Load cleaned CSV and global yearly counts into `data/biomed.db`."""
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

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        create_schema(conn)
        counts = load_database(conn, df, yearly_counts)

    print(f"Successfully built SQLite database at {DB_PATH}\n")
    print("=== Loaded Table Row Counts ===")
    for table_name, row_count in counts.items():
        print(f"- {table_name}: {row_count} rows")


if __name__ == "__main__":
    main()
