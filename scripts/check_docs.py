#!/usr/bin/env python3
"""
Pre-commit hook: warn if source files are staged but docs are not updated.

Exits 0 (allow commit) always — this is a WARNING hook, not a blocker.
Blocking would prevent hotfixes. The warning is surfaced in commit output.
"""

import subprocess
import sys


def get_staged_files() -> list[str]:
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip().splitlines()


SOURCE_EXTENSIONS = {".py", ".tf"}
DOC_FILES = {
    "specs/todo.md",
    "README.md",
    "CLAUDE.md",
    "app/CLAUDE.md",
    "infra/CLAUDE.md",
    "docs/index.md",
    "docs/requirements.md",
    "docs/architecture.md",
    "docs/api-spec.md",
    "docs/data-schema.md",
    "docs/security.md",
    "docs/operations.md",
}


def main() -> int:
    staged = get_staged_files()
    if not staged:
        return 0

    source_changed = any(
        any(f.endswith(ext) for ext in SOURCE_EXTENSIONS) for f in staged
    )
    docs_changed = any(f in DOC_FILES for f in staged)

    if source_changed and not docs_changed:
        print(
            "\n"
            "┌─────────────────────────────────────────────────────┐\n"
            "│  DOCS CHECK: source changed, no doc files staged    │\n"
            "│                                                     │\n"
            "│  Consider updating before this commit:              │\n"
            "│    • specs/todo.md  — task status                   │\n"
            "│    • README.md      — if interface changed          │\n"
            "│    • app/CLAUDE.md  — if app conventions changed    │\n"
            "│    • infra/CLAUDE.md — if infra playbook changed    │\n"
            "│                                                     │\n"
            "│  (commit is NOT blocked — this is advisory only)   │\n"
            "└─────────────────────────────────────────────────────┘",
            file=sys.stderr,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
