"""In-memory catalog search logic — pure functions, no side effects."""

import json
from pathlib import Path


def load_metadata(path: str) -> list[dict]:
    """Load dataset metadata from a JSON file into memory."""
    metadata_path = Path(path)
    with metadata_path.open(encoding="utf-8") as f:
        return json.load(f)


def search_datasets(
    datasets: list[dict],
    query: str | None = None,
    tags: list[str] | None = None,
    format: str | None = None,
) -> list[dict]:
    """
    Filter datasets in memory using list comprehensions.
    Returns a new list — never mutates the input.

    Args:
        datasets: Source list of dataset dicts.
        query:    Case-insensitive substring matched against title + description.
        tags:     All specified tags must be present (AND match).
        format:   Exact match on the format field (e.g. "csv", "xlsx").
    """
    results = datasets

    if query:
        q = query.lower()
        results = [
            d
            for d in results
            if q in d.get("title", "").lower() or q in d.get("description", "").lower()
        ]

    if tags:
        results = [d for d in results if all(tag in d.get("tags", []) for tag in tags)]

    if format:
        results = [d for d in results if d.get("format") == format]

    return results


def find_by_id(datasets: list[dict], dataset_id: str) -> dict | None:
    """Return the dataset with the given id, or None if not found."""
    return next((d for d in datasets if d.get("id") == dataset_id), None)
