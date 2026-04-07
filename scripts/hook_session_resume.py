#!/usr/bin/env python3
"""
Stop hook: session handoff reminder and specs/todo.md timestamp update.

Outputs reminders to stderr and updates the last-session timestamp
in specs/todo.md Session Handoff section.
"""

import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
TODO_PATH = PROJECT_ROOT / "specs" / "todo.md"
HANDOFF_HEADER = "## Session Handoff"
HANDOFF_TEMPLATE = """
## Session Handoff

**Last session**: {date}

### Completed this session
- (fill before ending)

### Next session should start with
- (fill before ending)

### Blockers / Notes
- None
"""


def count_active_tasks(content: str) -> int:
    return len(re.findall(r"^- \[ \]", content, re.MULTILINE))


def update_timestamp(content: str, today: str) -> str:
    """Update 'Last session' date if Session Handoff section exists."""
    return re.sub(
        r"(\*\*Last session\*\*: ).*",
        rf"\g<1>{today}",
        content,
    )


def main() -> int:
    try:
        json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        pass

    today = date.today().isoformat()

    if not TODO_PATH.exists():
        print("[SessionHandoff] specs/todo.md not found — skipping", file=sys.stderr)
        return 0

    content = TODO_PATH.read_text(encoding="utf-8")
    active_count = count_active_tasks(content)

    # Append Session Handoff section if missing
    if HANDOFF_HEADER not in content:
        content += HANDOFF_TEMPLATE.format(date=today)
        TODO_PATH.write_text(content, encoding="utf-8")
        print(
            "[SessionHandoff] Added Session Handoff section to specs/todo.md",
            file=sys.stderr,
        )
    else:
        # Update timestamp only
        updated = update_timestamp(content, today)
        if updated != content:
            TODO_PATH.write_text(updated, encoding="utf-8")

    # Print reminder to stderr (visible to Claude on next interaction)
    print(
        f"\n[SessionHandoff] {active_count} active task(s) remaining in specs/todo.md",
        file=sys.stderr,
    )
    if active_count > 0:
        print(
            "[SessionHandoff] Update the Session Handoff section before ending:\n"
            "  - What you completed this session\n"
            "  - What the next session should start with",
            file=sys.stderr,
        )

    # DocsSync: check for code changes without docs updates
    _check_docs_sync()

    return 0


def _check_docs_sync() -> None:
    """Warn if code files were changed but no docs/ files were updated."""
    try:
        sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
        from parse_doc_index import docs_for_file, load_trigger_map

        result = subprocess.run(
            ["git", "diff", "--name-only", "HEAD"],
            capture_output=True,
            text=True,
            cwd=PROJECT_ROOT,
        )
        changed_files = result.stdout.strip().splitlines()
        if not changed_files:
            return

        trigger_map = load_trigger_map()
        docs_changed = {f for f in changed_files if f.startswith("docs/")}

        stale_docs: set[str] = set()
        for f in changed_files:
            for doc in docs_for_file(f, trigger_map):
                doc_file = f"docs/{doc}.md"
                if doc_file not in docs_changed:
                    stale_docs.add(doc)

        if stale_docs:
            print(
                f"\n[DocsSync] WARNING: {len(stale_docs)} document(s) may be stale:",
                file=sys.stderr,
            )
            for doc in sorted(stale_docs):
                print(f"  → docs/{doc}.md", file=sys.stderr)
            print(
                "[DocsSync] Run /sync-docs skill before ending the session.",
                file=sys.stderr,
            )
    except Exception:
        pass  # Never block session end due to docs check failure


if __name__ == "__main__":
    sys.exit(main())
