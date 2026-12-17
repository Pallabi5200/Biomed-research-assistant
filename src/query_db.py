"""Run analytical SQL queries (JOINs, GROUP BY, and CTEs) against `data/biomed.db`."""

from pathlib import Path
import sqlite3
import sys

import pandas as pd

from src.load_db import DB_PATH

# Query 1: INNER JOIN + GROUP BY + HAVING
TOP_JOURNALS_BY_CITATIONS_SQL = """
SELECT
    j.journal_title,
    COUNT(p.paper_id) AS paper_count,
    ROUND(AVG(p.cited_by_count), 1) AS avg_citations,
    MAX(p.cited_by_count) AS max_citations
FROM papers AS p
INNER JOIN journals AS j
    ON p.journal_id = j.journal_id
WHERE j.journal_title != 'Unknown'
GROUP BY j.journal_title
HAVING COUNT(p.paper_id) >= 3
ORDER BY avg_citations DESC
LIMIT 10;
"""

# Query 2: CTE (WITH ... AS) + LEFT JOIN across global counts and sample stats
YEARLY_TREND_WITH_CITATIONS_SQL = """
WITH yearly_sample_stats AS (
    SELECT
        pub_year,
        COUNT(paper_id) AS sampled_papers,
        ROUND(AVG(cited_by_count), 1) AS avg_citations,
        MAX(cited_by_count) AS max_citations
    FROM papers
    WHERE pub_year IS NOT NULL
    GROUP BY pub_year
)
SELECT
    g.pub_year,
    g.total_europe_pmc_hits AS global_hits,
    s.sampled_papers,
    s.avg_citations,
    s.max_citations
FROM yearly_global_counts AS g
LEFT JOIN yearly_sample_stats AS s
    ON g.pub_year = s.pub_year
ORDER BY g.pub_year ASC;
"""

# Query 3: CTE + Window Function (ROW_NUMBER) + INNER JOIN
TOP_PAPER_PER_YEAR_SQL = """
WITH ranked_papers AS (
    SELECT
        p.pub_year,
        p.cited_by_count,
        j.journal_title,
        p.title,
        ROW_NUMBER() OVER (
            PARTITION BY p.pub_year
            ORDER BY p.cited_by_count DESC, p.paper_id ASC
        ) AS year_rank
    FROM papers AS p
    INNER JOIN journals AS j
        ON p.journal_id = j.journal_id
    WHERE p.pub_year IS NOT NULL
)
SELECT
    pub_year,
    cited_by_count,
    journal_title,
    title
FROM ranked_papers
WHERE year_rank = 1
ORDER BY pub_year ASC;
"""


def run_query(conn: sqlite3.Connection, sql: str) -> pd.DataFrame:
    """Execute a SQL SELECT statement and return the results as a Pandas DataFrame."""
    return pd.read_sql_query(sql, conn)


def main(db_path: Path = DB_PATH) -> None:
    """Run 3 analytical SQL queries against the local SQLite database."""
    if not db_path.exists():
        print(
            f"SQLite database not found at {db_path}. "
            "Run `python -m src.load_db` first to build it.",
            file=sys.stderr,
        )
        sys.exit(1)

    with sqlite3.connect(db_path) as conn:
        print("=== Query 1: Top Journals by Average Citations (JOIN + GROUP BY + HAVING >= 3) ===")
        q1 = run_query(conn, TOP_JOURNALS_BY_CITATIONS_SQL)
        print(q1.to_string(index=False))
        print()

        print("=== Query 2: Global Yearly Output vs. Sample Citation Stats (CTE + LEFT JOIN) ===")
        q2 = run_query(conn, YEARLY_TREND_WITH_CITATIONS_SQL)
        print(q2.to_string(index=False))
        print()

        print("=== Query 3: Top-Cited Alzheimer's Paper per Year (CTE + ROW_NUMBER + JOIN) ===")
        q3 = run_query(conn, TOP_PAPER_PER_YEAR_SQL)
        print(q3.to_string(index=False, max_colwidth=50))


if __name__ == "__main__":
    main()
