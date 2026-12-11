"""Fetch biomedical paper metadata from the Europe PMC REST API.

This module demonstrates a clean, beginner-friendly HTTP GET workflow using
Python's `requests` library:
1. Build query parameters safely.
2. Send an HTTP GET request with a timeout.
3. Validate the HTTP status code before parsing JSON.
4. Extract and display selected fields without crashing on missing keys.
"""

import sys  # Used to write errors to stderr and exit with a non-zero status code
from typing import Any  # Type hint meaning "a dictionary value can be any type"

import requests  # Popular third-party library for making HTTP requests in Python

# --- Configuration Constants ---
# Putting settings at the top in UPPERCASE makes them easy to find and update
# without digging into the function logic below.
EUROPE_PMC_SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
DEFAULT_QUERY = "Alzheimer's disease"
DEFAULT_PAGE_SIZE = 20  # How many paper records to ask the API to return
DEFAULT_DISPLAY_LIMIT = 5  # How many papers to print in the terminal
REQUEST_TIMEOUT_SECONDS = 15  # Max seconds to wait before giving up on the server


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
    # 1. Build HTTP query parameters as a Python dictionary.
    # Instead of manually building a URL string like "...?query=Alzheimer's disease",
    # passing `params` lets `requests` automatically URL-encode special characters
    # (turning spaces into '+' and "'" into '%27').
    params = {
        "query": query,
        "format": "json",  # Ask the API for JSON instead of XML
        "resultType": "lite",  # Compact metadata (title, pubYear, authors, journal)
        "pageSize": page_size,
    }

    # 2. Send an HTTP GET request (GET = "read/fetch data from a server").
    # Always set a `timeout`: without it, Python could wait forever if the server stalls.
    response = requests.get(
        EUROPE_PMC_SEARCH_URL,
        params=params,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )

    # 3. Check the HTTP status code (e.g., 200 = OK, 404 = Not Found, 503 = Server Busy).
    # By default, `requests` does NOT raise an exception on 4xx/5xx responses.
    # Calling `raise_for_status()` immediately stops execution with a clear error
    # if the server failed, rather than crashing later while trying to read JSON.
    response.raise_for_status()

    # 4. Parse the JSON response body into standard Python dicts and lists.
    payload = response.json()

    # 5. Safely navigate nested keys: payload["resultList"]["result"].
    # Using `.get(key, default)` prevents a `KeyError` crash if the API ever omits a key.
    return payload.get("resultList", {}).get("result", [])


def display_paper_summaries(
    papers: list[dict[str, Any]], limit: int = DEFAULT_DISPLAY_LIMIT
) -> None:
    """Print the publication year and title for the first `limit` papers.

    Keeping printing separate from `fetch_papers()` means we can reuse
    `fetch_papers()` later (e.g., loading results into Pandas in Week 2)
    without forcing terminal output.
    """
    if not papers:
        print("No papers found.")
        return

    print(f"Fetched {len(papers)} papers. Showing the first {min(limit, len(papers))}:\n")

    # `papers[:limit]` slices the list to just the first 5 items.
    # `enumerate(..., start=1)` gives us a human-friendly 1, 2, 3... counter.
    for idx, paper in enumerate(papers[:limit], start=1):
        # Use `.get()` with fallback defaults because real-world API records
        # sometimes have missing titles or publication years.
        title = paper.get("title", "Untitled").strip()
        pub_year = paper.get("pubYear", "Unknown")
        print(f"{idx}. [{pub_year}] {title}")


def main() -> None:
    """Run the Day 1 Europe PMC fetch and display workflow."""
    # `requests.RequestException` is the base class for all `requests` errors
    # (timeouts, no internet, DNS errors, and HTTP 4xx/5xx from `raise_for_status()`).
    try:
        papers = fetch_papers(query=DEFAULT_QUERY, page_size=DEFAULT_PAGE_SIZE)
    except requests.RequestException as exc:
        # Print errors to `sys.stderr` (standard error) and exit with code 1
        # so shells/scripts know the command failed.
        print(f"Error fetching papers from Europe PMC: {exc}", file=sys.stderr)
        sys.exit(1)

    display_paper_summaries(papers, limit=DEFAULT_DISPLAY_LIMIT)


# This guard ensures `main()` only runs when you execute this file directly
# (e.g., `python fetch_papers.py`). If another script imports `fetch_papers`
# in Week 2, Python won't accidentally trigger an API call on import.
if __name__ == "__main__":
    main()
