# Sync Docs Skill

Detect and update stale product documentation in `docs/` based on code changes.

## When to Activate

- After completing a feature or bugfix that touches `app/` or `infra/` files
- Before creating a Pull Request
- When PostToolUse hook reports `[DocsSync]` notifications
- When Stop hook reports docs sync warnings

## Procedure

### Step 1: Identify Changed Files

```bash
git diff --name-only HEAD~1  # committed changes
# or
git diff --name-only         # unstaged changes
```

### Step 2: Consult the Trigger Map

Read `docs/index.md` — the **Code-to-Document Map** table (between `TRIGGER_MAP_START` and `TRIGGER_MAP_END` markers).

Match each changed file against the pattern column to find which documents need updating.

### Step 3: Review Each Affected Document

For each document that needs updating:

1. Read the current document
2. Read the corresponding source code
3. Compare: are the document contents still accurate?
4. If stale: update only the affected section(s)
5. Add a Change Log entry at the bottom: `- YYYY-MM-DD: <what changed>`

### Step 4: Update Index if Needed

If new code files were added or file-to-doc mappings changed, update `docs/index.md`.

### Step 5: Verify

- No broken cross-references between documents
- Requirement IDs (FR-01, NFR-01) are consistent
- Change Log has today's date

## Rules

- NEVER delete existing content without replacement
- ALWAYS add a Change Log entry when updating
- Document what IS implemented — not aspirational content
- Each doc update should be a focused, reviewable change
- Use Japanese for domain terms, English for technical terms (consistent with codebase)
