"""Fetch Alzheimer's papers with full abstracts (`resultType=core`) from Europe PMC."""

from pathlib import Path
import sys
from typing import Any

import requests

from src.fetch_papers import (
    DEFAULT_QUERY,
    EUROPE_PMC_SEARCH_URL,
    REQUEST_TIMEOUT_SECONDS,
    save_json,
)

ABSTRACT_QUERY = f"{DEFAULT_QUERY} AND HAS_ABSTRACT:y"
ABSTRACT_PAGE_SIZE = 100
ABSTRACTS_RAW_PATH = Path("data/raw/alzheimers_abstracts.json")


def _extract_journal_title(paper: dict[str, Any]) -> str:
    """Safely extract journal title from Europe PMC `core` metadata."""
    direct = paper.get("journalTitle")
    if direct:
        return str(direct).strip()
    nested = paper.get("journalInfo", {}).get("journal", {}).get("title")
    if nested:
        return str(nested).strip()
    return "Unknown"


def fetch_abstract_papers(
    query: str = ABSTRACT_QUERY, page_size: int = ABSTRACT_PAGE_SIZE
) -> list[dict[str, Any]]:
    """Query Europe PMC with `resultType=core` to retrieve full paper abstracts."""
    params = {
        "query": query,
        "format": "json",
        "resultType": "core",  # `core` includes full `abstractText` (unlike `lite`)
        "pageSize": page_size,
    }

    response = requests.get(
        EUROPE_PMC_SEARCH_URL,
        params=params,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()

    payload = response.json()
    raw_results = payload.get("resultList", {}).get("result", [])

    # Keep only records with a non-empty abstract and normalize key citation fields.
    abstract_records: list[dict[str, Any]] = []
    for paper in raw_results:
        abstract_text = (paper.get("abstractText") or "").strip()
        if not abstract_text:
            continue

        abstract_records.append(
            {
                "pmid": str(paper["pmid"]).strip() if paper.get("pmid") else None,
                "title": (paper.get("title") or "Untitled").strip(),
                "pub_year": str(paper.get("pubYear") or "Unknown").strip(),
                "journal_title": _extract_journal_title(paper),
                "author_string": (paper.get("authorString") or "Unknown").strip(),
                "cited_by_count": int(paper.get("citedByCount") or 0),
                "abstract_text": abstract_text,
            }
        )

    return abstract_records


def main() -> None:
    """Download Alzheimer's abstracts from Europe PMC and cache them to JSON."""
    try:
        records = fetch_abstract_papers(query=ABSTRACT_QUERY, page_size=ABSTRACT_PAGE_SIZE)
    except requests.RequestException as exc:
        print(f"Error fetching abstracts from Europe PMC: {exc}", file=sys.stderr)
        sys.exit(1)

    saved_path = save_json(records, ABSTRACTS_RAW_PATH)
    avg_words = (
        sum(len(item["abstract_text"].split()) for item in records) / len(records)
        if records
        else 0.0
    )

    print(f"Saved {len(records)} Alzheimer's papers with full abstracts to {saved_path}")
    print(f"Average abstract length: {avg_words:.1f} words\n")
    for idx, item in enumerate(records[:3], start=1):
        pmid_label = f"PMID:{item['pmid']}" if item["pmid"] else "No PMID"
        print(f"{idx}. [{item['pub_year']}] ({pmid_label}) {item['title']}")


if __name__ == "__main__":
    main()
