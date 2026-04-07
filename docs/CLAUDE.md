# Docs Guidelines

> Loaded automatically when working in `docs/`. Root rules apply too — see `../CLAUDE.md`.

## Role Separation

| | `specs/` | `docs/` |
|--|---------|---------|
| Reader | AI agents | Stakeholders |
| Direction | Future (what to do) | Present (what is implemented) |
| Update cadence | Every session | On code change |

Never copy `specs/` verbatim — restructure for the audience.

## Format Rules
- All docs are Markdown with a `## Change Log` section at the bottom.
- Use requirement IDs (FR-01, NFR-01) consistently across all docs.
- Code paths are relative from project root (e.g., `app/main.py`).
- Document what IS implemented, not what SHOULD BE.

## Update Protocol
1. Check `docs/index.md` trigger map to find which docs need updating.
2. Update only affected sections — do not rewrite entire documents.
3. Add a Change Log entry: `- YYYY-MM-DD: <summary>`.
4. Verify internal cross-references remain valid.

## Audiences
| Document | Primary Reader |
|----------|---------------|
| requirements.md | PM, fork users |
| architecture.md | Developers, infra |
| api-spec.md | API consumers |
| data-schema.md | Data managers |
| security.md | Security audit |
| operations.md | Ops, on-call |

## Sync
Use the `/sync-docs` skill after code changes.
