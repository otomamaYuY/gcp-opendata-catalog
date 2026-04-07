#!/usr/bin/env python3
"""
PostToolUse hook: auto-run pytest after editing app source files.

Triggers on Edit tool use for app/**/*.py files (excluding test files).
Always exits 0 (advisory only — PostToolUse cannot block).
"""

import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent


# Lazy import to avoid slowing down every hook invocation
def _get_trigger_map() -> dict:
    try:
        sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
        from parse_doc_index import docs_for_file, load_trigger_map

        return load_trigger_map(), docs_for_file
    except Exception:
        return {}, lambda *_: []


def should_run_tests(file_path: str) -> bool:
    normalized = file_path.replace("\\", "/")
    if not normalized.endswith(".py"):
        return False
    # Must be inside the app/ directory (absolute or relative path)
    if not (normalized.startswith("app/") or "/app/" in normalized):
        return False
    # Skip test files — TDD workflow edits them in incomplete states
    if "/tests/" in normalized or "/test_" in normalized:
        return False
    # Skip __init__.py — no logic to test
    if normalized.endswith("__init__.py"):
        return False
    return True


def main() -> int:
    try:
        hook_input = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        return 0

    # Echo stdin back to stdout (required by hook protocol)
    print(json.dumps(hook_input))

    file_path = hook_input.get("tool_input", {}).get("file_path", "")
    if not should_run_tests(file_path):
        return 0

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests/",
            "-q",
            "--tb=line",
            "--no-header",
        ],
        cwd=PROJECT_ROOT / "app",
        capture_output=True,
        text=True,
        timeout=30,
    )

    if result.returncode == 0:
        # Extract summary line (last non-empty line)
        summary = next(
            (line for line in reversed(result.stdout.splitlines()) if line.strip()),
            "passed",
        )
        print(f"[AutoTest] {summary}", file=sys.stderr)
    else:
        print("[AutoTest] FAILED — fix before committing:", file=sys.stderr)
        for line in result.stdout.splitlines()[-10:]:
            print(f"  {line}", file=sys.stderr)

    # DocsSync: notify which documents may need updating
    trigger_map, docs_for_file_fn = _get_trigger_map()
    if trigger_map:
        affected_docs = docs_for_file_fn(file_path, trigger_map)
        if affected_docs:
            print(
                f"[DocsSync] {file_path.split('/')[-1]} changed"
                f" → consider updating: {', '.join(affected_docs)}",
                file=sys.stderr,
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
