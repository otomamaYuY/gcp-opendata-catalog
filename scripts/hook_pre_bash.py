#!/usr/bin/env python3
"""
PreToolUse hook: block dangerous Bash commands.

Exit code 2 = BLOCK the tool call.
Exit code 0 = ALLOW (echo stdin to stdout).
"""
import json
import re
import sys


# Only match commands that are unambiguously destructive and unlikely
# to appear as text in commit messages or heredocs.
BLOCK_RULES: list[tuple[str, re.Pattern[str], str]] = [
    (
        "rm -rf targeting root, home, or current dir",
        re.compile(r"\brm\s+-rf\s+(/(?!\S)|~/|C:\\|\.(?:/|\s|$))"),
        "rm -rf with a broad target is blocked. Specify a precise subdirectory.",
    ),
    (
        "terraform destroy without --target",
        # Only match when terraform is the leading command token
        re.compile(r"(?:^|&&|;|\|\|)\s*terraform\s+destroy\b(?!.*--target\b)"),
        "terraform destroy (full teardown) is blocked. Use --target to destroy a specific resource.",
    ),
]


def main() -> int:
    try:
        hook_input = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        # Malformed input — allow through to avoid blocking legitimate ops
        print("{}")
        return 0

    command = hook_input.get("tool_input", {}).get("command", "")

    for rule_name, pattern, message in BLOCK_RULES:
        if pattern.search(command):
            print(
                f"\n[BLOCKED] {rule_name}\n{message}\n"
                f"Command: {command!r}",
                file=sys.stderr,
            )
            return 2

    # Safe — echo stdin to stdout and allow
    print(json.dumps(hook_input))
    return 0


if __name__ == "__main__":
    sys.exit(main())
