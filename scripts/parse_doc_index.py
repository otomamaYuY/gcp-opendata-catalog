#!/usr/bin/env python3
"""
Parse the trigger map table from docs/index.md.

Returns a mapping of {file_pattern: [doc_names]} used by hooks
and the sync-docs skill to identify which documents need updating.

The table must be wrapped in HTML comments:
  <!-- TRIGGER_MAP_START -->
  | Code File Pattern | Documents to Update |
  ...
  <!-- TRIGGER_MAP_END -->
"""

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
INDEX_PATH = PROJECT_ROOT / "docs" / "index.md"


def load_trigger_map() -> dict[str, list[str]]:
    """
    Parse and return the trigger map from docs/index.md.

    Returns:
        Dict mapping file pattern strings to lists of doc names.
        Returns empty dict if file is missing or table is malformed.
    """
    if not INDEX_PATH.exists():
        return {}

    content = INDEX_PATH.read_text(encoding="utf-8")

    # Extract table between markers
    match = re.search(
        r"<!-- TRIGGER_MAP_START -->(.*?)<!-- TRIGGER_MAP_END -->",
        content,
        re.DOTALL,
    )
    if not match:
        return {}

    table_text = match.group(1)
    result: dict[str, list[str]] = {}

    for line in table_text.splitlines():
        line = line.strip()
        if not line.startswith("|") or "---" in line or "Code File Pattern" in line:
            continue
        parts = [cell.strip() for cell in line.strip("|").split("|")]
        if len(parts) < 2:
            continue
        pattern = parts[0].strip()
        docs_raw = parts[1].strip()
        if not pattern or not docs_raw:
            continue
        docs = [d.strip() for d in docs_raw.split(",") if d.strip()]
        result[pattern] = docs

    return result


def docs_for_file(file_path: str, trigger_map: dict[str, list[str]]) -> list[str]:
    """
    Return the list of document names that should be updated for a given file path.

    Args:
        file_path: Relative or absolute path of the changed file.
        trigger_map: Output of load_trigger_map().

    Returns:
        Sorted, deduplicated list of document names.
    """
    normalized = file_path.replace("\\", "/")
    matched: set[str] = set()

    for pattern, docs in trigger_map.items():
        if normalized.startswith(pattern) or f"/{pattern.rstrip('/')}" in normalized:
            matched.update(docs)

    return sorted(matched)


if __name__ == "__main__":
    import sys

    trigger_map = load_trigger_map()
    if not trigger_map:
        print("No trigger map found in docs/index.md", file=sys.stderr)
        sys.exit(1)

    print(f"Loaded {len(trigger_map)} patterns:")
    for pattern, docs in trigger_map.items():
        print(f"  {pattern} -> {', '.join(docs)}")
