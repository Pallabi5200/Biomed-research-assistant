"""Fetch multi-year Alzheimer's paper metadata and yearly counts from Europe PMC."""

import json
from pathlib import Path
import sys
from typing import Any

import requests

EUROPE_PMC_SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
DEFAULT_QUERY = "Alzheimer's disease"
START_YEAR = 2016
END_YEAR = 2025
PAPERS_PER_YEAR = 30
DEFAULT_DISPLAY_LIMIT = 5
REQUEST_TIMEOUT_SECONDS = 45
RAW_DATA_PATH = Path("data/raw/alzheimers_papers.json")
YEARLY_COUNTS_PATH = Path("data/raw/yearly_publication_counts.json")


def fetch_papers_for_year(
    query: str,
    year: int,
    page_size: int = PAPERS_PER_YEAR,
    session: requests.Session | None = None,
) -> tuple[list[dict[str, Any]], int]:
    """Query Europe PMC for a single publication year and return sample papers + total hits.

    Args:
        query: Biomedical search phrase (e.g., `"Alzheimer's disease"`).
        year: Four-digit publication year to filter by (`PUB_YEAR:<year>`).
        page_size: Number of sample paper records to fetch for this year.
        session: Optional `requests.Session` to reuse the HTTPS connection across calls.

    Returns:
        A tuple of `(papers, hit_count)` where `hit_count` is the total number of
        matching records indexed in Europe PMC for that year.
    """
    year_query = f"{query} AND PUB_YEAR:{year}"
    params = {
        "query": year_query,
        "format": "json",
        "resultType": "lite",
        "pageSize": page_size,
    }

    http_client = session if session is not None else requests
    response = http_client.get(
        EUROPE_PMC_SEARCH_URL,
        params=params,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()

    payload = response.json()
    papers = payload.get("resultList", {}).get("result", [])
    hit_count = int(payload.get("hitCount", 0))
    return papers, hit_count


def fetch_multi_year_papers(
    query: str = DEFAULT_QUERY,
    start_year: int = START_YEAR,
    end_year: int = END_YEAR,
    papers_per_year: int = PAPERS_PER_YEAR,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Fetch a balanced sample of papers and true yearly hit counts across a year range."""
    all_papers: list[dict[str, Any]] = []
    yearly_counts: dict[str, int] = {}

    # Reuse one HTTPS session across all 10 yearly requests for faster, cleaner networking.
    with requests.Session() as session:
        for year in range(start_year, end_year + 1):
            papers, hit_count = fetch_papers_for_year(
                query=query,
                year=year,
                page_size=papers_per_year,
                session=session,
            )
            all_papers.extend(papers)
            yearly_counts[str(year)] = hit_count
            print(
                f"Year {year}: fetched {len(papers)} sample papers "
                f"(total Europe PMC hits: {hit_count:,})"
            )

    return all_papers, yearly_counts


def save_json(data: Any, output_path: Path) -> Path:
    """Save a Python list or dict to a UTF-8 JSON file, creating parent folders if needed."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
    return output_path


def display_paper_summaries(
    papers: list[dict[str, Any]], limit: int = DEFAULT_DISPLAY_LIMIT
) -> None:
    """Print the publication year and title for the first `limit` papers."""
    if not papers:
        print("No papers found.")
        return

    print(f"\nFetched {len(papers)} total sample papers. Showing the first {min(limit, len(papers))}:\n")
    for idx, paper in enumerate(papers[:limit], start=1):
        title = paper.get("title", "Untitled").strip()
        pub_year = paper.get("pubYear", "Unknown")
        print(f"{idx}. [{pub_year}] {title}")


def main() -> None:
    """Fetch 2016–2025 Alzheimer's papers and global yearly counts from Europe PMC."""
    try:
        papers, yearly_counts = fetch_multi_year_papers(
            query=DEFAULT_QUERY,
            start_year=START_YEAR,
            end_year=END_YEAR,
            papers_per_year=PAPERS_PER_YEAR,
        )
    except requests.RequestException as exc:
        print(f"Error fetching papers from Europe PMC: {exc}", file=sys.stderr)
        sys.exit(1)

    papers_path = save_json(papers, RAW_DATA_PATH)
    counts_path = save_json(yearly_counts, YEARLY_COUNTS_PATH)
    print(f"\nSaved {len(papers)} raw paper records to {papers_path}")
    print(f"Saved yearly publication counts to {counts_path}")
    display_paper_summaries(papers, limit=DEFAULT_DISPLAY_LIMIT)


if __name__ == "__main__":
    main()
