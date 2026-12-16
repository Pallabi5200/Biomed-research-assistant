"""Fetch biomedical paper metadata from the Europe PMC REST API and save raw JSON."""

import json
from pathlib import Path
import sys
from typing import Any

import requests

EUROPE_PMC_SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
DEFAULT_QUERY = "Alzheimer's disease"
DEFAULT_PAGE_SIZE = 200
DEFAULT_DISPLAY_LIMIT = 5
REQUEST_TIMEOUT_SECONDS = 30
RAW_DATA_PATH = Path("data/raw/alzheimers_papers.json")


def fetch_papers(query: str, page_size: int = DEFAULT_PAGE_SIZE) -> list[dict[str, Any]]:
    """Query Europe PMC for papers matching `query` and return metadata records.

    Args:
        query: Search term sent to the Europe PMC REST API.
        page_size: Number of paper records to request in a single page.

    Returns:
        A list of paper metadata dictionaries from `resultList.result`.

    Raises:
        requests.RequestException: If the network call fails or returns a non-2xx status.
    """
    params = {
        "query": query,
        "format": "json",
        "resultType": "lite",
        "pageSize": page_size,
    }

    response = requests.get(
        EUROPE_PMC_SEARCH_URL,
        params=params,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()

    payload = response.json()
    return payload.get("resultList", {}).get("result", [])


def save_papers_to_json(
    papers: list[dict[str, Any]], output_path: Path = RAW_DATA_PATH
) -> Path:
    """Save raw paper metadata records to a UTF-8 JSON file.

    Creates parent directories automatically if they do not exist.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        # `ensure_ascii=False` preserves biomedical symbols (e.g., Greek letters) cleanly.
        json.dump(papers, file, indent=2, ensure_ascii=False)
    return output_path


def display_paper_summaries(
    papers: list[dict[str, Any]], limit: int = DEFAULT_DISPLAY_LIMIT
) -> None:
    """Print the publication year and title for the first `limit` papers."""
    if not papers:
        print("No papers found.")
        return

    print(f"Fetched {len(papers)} papers. Showing the first {min(limit, len(papers))}:\n")
    for idx, paper in enumerate(papers[:limit], start=1):
        title = paper.get("title", "Untitled").strip()
        pub_year = paper.get("pubYear", "Unknown")
        print(f"{idx}. [{pub_year}] {title}")


def main() -> None:
    """Fetch Alzheimer's papers from Europe PMC, save raw JSON, and preview results."""
    try:
        papers = fetch_papers(query=DEFAULT_QUERY, page_size=DEFAULT_PAGE_SIZE)
    except requests.RequestException as exc:
        print(f"Error fetching papers from Europe PMC: {exc}", file=sys.stderr)
        sys.exit(1)

    saved_path = save_papers_to_json(papers, output_path=RAW_DATA_PATH)
    print(f"Saved {len(papers)} raw paper records to {saved_path}\n")
    display_paper_summaries(papers, limit=DEFAULT_DISPLAY_LIMIT)


if __name__ == "__main__":
    main()
