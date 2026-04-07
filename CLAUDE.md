# AI Development Guidelines (Claude Code Auto-Dev)

## Project Overview
- **Goal**: OSS template for a generic Open Data Catalog (large CSVs). Secure, high-speed, 24/7 public access. Designed for **AI-Driven Development**.
- **Architecture (DB-less Serverless)**:
  - **App**: Cloud Run (Python/FastAPI) + in-memory JSON search — no RDBMS, no DB connection limits.
  - **Storage**: Cloud Storage (GCS).
  - **Security**: Global LB + Cloud Armor (WAF) + Cloud CDN — all threat response via IaC.
  - **Infra**: Terraform (`/infra`). See `infra/CLAUDE.md` for threat response procedures.

## Workflow (Strict Phases)
Complete each phase fully before proceeding.

- **Phase 1 (Infra)**: Build GCS, Cloud Run, LB, Cloud Armor in `infra/` via Terraform.
- **Phase 2 (App)**: Build FastAPI app in `app/`. Verify locally with `make dev-app`.
- **Phase 3 (Deploy)**: Deploy to Cloud Run. Verify all traffic flows through LB + Cloud Armor.

## Definition of Done
Before any task is complete, ALL of the following must pass:

1. `make test` — 100% pytest pass rate (add tests for any new Python logic in `app/tests/`)
2. `make format` — auto-format Python + Terraform
3. `make lint` — pre-commit: detect-private-key, ruff, terraform_validate, checkov
4. `make get-diff` — review `git diff` + `terraform plan` to catch accidental deletions

**DO NOT bypass failures.** Fix the root cause immediately.

## Core Rules
- **No databases.** Filter `app/data/metadata.json` in memory with list comprehensions.
- **Threats via IaC only.** Never touch the GCP Console. Edit `infra/security.tf` → `make deploy-infra`. See `infra/CLAUDE.md`.
- **UI/UX**: Accessible, comfortable whitespace — suitable for official open data portals.

## Commands

| Task | Command |
|------|---------|
| ローカル開発 | `make dev-app` |
| テスト | `make test` |
| フォーマット | `make format` |
| セキュリティ検査 | `make lint` |
| インフラ確認 | `cd infra && terraform plan` |
| 全デプロイ | `make deploy-all` |
| LB 検証 | `make verify-lb` |
| 差分確認 | `make get-diff` |

## SDD Protocol
`specs/` is the source of truth for AI agents:
- `specs/spec.md` — Requirements (read first)
- `specs/plan.md` — Execution phases
- `specs/todo.md` — **Update when any task is done**

## Context Management
- **Session start**: Read `specs/todo.md` Session Handoff section first. Read `spec.md`/`plan.md` only if tasks are unclear.
- **Mid-session**: Run `/compact` after completing a milestone or when switching focus (e.g., infra→app).
- **Session end**: Update `specs/todo.md` Session Handoff before `/clear`. The Stop hook will remind you.

## Sub-agent Policy
Use agents proactively — do not wait to be asked:
- `code-reviewer`: after writing or modifying Python code
- `security-reviewer`: before any `security.tf` change
- `tdd-guide`: when adding new endpoints or service functions
- `planner`: for multi-file changes spanning `infra/` and `app/`

Sub-agents inherit all CLAUDE.md rules automatically.

## Sub-directory Guides
- `app/CLAUDE.md` — FastAPI app conventions, test rules
- `infra/CLAUDE.md` — Terraform ops, threat response playbook, GCP resource reference
- `docs/CLAUDE.md` — Product documentation conventions, update protocol
