# AI Development Guidelines (Claude Code Auto-Dev)

## Project Overview
- **Goal**: An OSS template for a generic Open Data Catalog (for serving large files like CSVs). It delivers large datasets securely and at high speeds 24/7 to public users. It is explicitly designed for **AI-Driven Development** so Claude Code can autonomously build features without losing context.
- **Architecture (In-House DevSecOps x DB-less Serverless)**:
  - **App & API**: Cloud Run (Python) + In-memory JSON search. We do not use any databases (RDBMS) to keep the app stateless, insanely fast, and immune to DB connection limits.
  - **Data Storage**: Cloud Storage (GCS).
  - **Security & DDoS Protection**: Global Load Balancer + Cloud Armor (WAF) + Cloud CDN. We manage all threats, rate limits, and IP blocks entirely via code (IaC) using GCP managed services.
  - **Infrastructure**: Google Cloud. We use Terraform (`/infra`) for everything to allow a minimal team (or solo + AI) to handle dev, ops, maintenance, and threat response natively.

## Workflow (Strict Phases)
You MUST complete the current phase entirely before proceeding to the next.

- **Phase 1 (Infra & Security)**:
  - Create infrastructure in `infra/` using Terraform. This includes GCS buckets, Cloud Run, Cloud Load Balancing, and Cloud Armor.
  - Write specific threat-response rules in Cloud Armor (e.g., rate limiting excessive requests per IP) so security is baked into the IaC.
- **Phase 2 (App Implementation)**:
  - Build the Python web app in `/app`. Implement the in-memory feature to search/filter the `app/data/metadata.json` data.
  - Verify searches and download links using dummy data via `make dev-app` locally.
- **Phase 3 (Deploy & Load Balancer Integration)**:
  - Deploy the `/app` to Cloud Run (`make deploy-app`). Verify that all external traffic flows securely through the Load Balancer and Cloud Armor before reaching the app.

## Definition of Done (Strict Quality & Security Gates)
We strictly enforce code quality and security at the Git commit level using `pre-commit`.
Before confirming *any* task is finished, you MUST pass this harness:
1. **Automated Testing (TDD)**: If you add logic to Python, add a test in `app/tests/`. Run `make test` to ensure a 100% pass rate.
2. **Formatting & Static Analysis**: Run `make format`. This auto-formats Python, JSON, Markdown, and Terraform code safely.
3. **Strict Security Linting (pre-commit)**: Run `make lint`. This triggers `gitleaks` (checks for hardcoded API keys/passwords), `detect-private-key`, and `terraform_validate`. If `make lint` or `git commit` fails with a security error, **DO NOT bypass it**. You MUST fix the hardcoded secret or formatting issue immediately.
4. **Diff & Infra Review**: Review changes using `make get-diff` (runs `git diff` and `terraform plan`). Make sure you didn't accidentally delete or break previous robust configurations.

## Operations & Threat Response Rules
1. **Handling Threats**: When an attack or abnormal access occurs, DO NOT fix it by clicking around the GCP Console. Instead, edit the Cloud Armor block in the `infra/security.tf` (e.g., adding an IP block rule at priority < 1000) and run `make deploy-infra`.
2. **Speed & Simplicity**: Never install a database. Use simple Python list comprehensions to filter the JSON data in memory. Keep the backend completely stateless and eliminate cold-start deaths.
3. **UI/UX**: Use a modern, highly accessible design with comfortable whitespace, suitable for official open data portals.

## Threat Response Playbook (IaC-Only)

### Block a specific IP
Edit `infra/security.tf`, add a new rule BEFORE priority 1000:
```hcl
rule {
  action   = "deny(403)"
  priority = 100
  match {
    versioned_expr = "SRC_IPS_V1"
    config { src_ip_ranges = ["1.2.3.4/32"] }
  }
  description = "Block attacker IP 1.2.3.4 - incident 2026-XX-XX"
}
```
Then run: `make deploy-infra`

### Tighten rate limit (e.g., during spike)
In `infra/security.tf`, change `count` in the rate_limit_threshold block:
```hcl
rate_limit_threshold {
  count        = 30  # reduced from 100
  interval_sec = 60
}
```
Then run: `make deploy-infra`

## AI Development Commands (Daily Ops)

| Task | Command |
|------|---------|
| ローカル開発 | `make dev-app` |
| テスト実行 | `make test` |
| フォーマット | `make format` |
| セキュリティ検査 | `make lint` |
| インフラ確認 | `cd infra && terraform plan` |
| 全デプロイ | `make deploy-all` |
| LB 検証 | `make verify-lb` |
| 変更差分確認 | `make get-diff` |

## SDD Protocol (for AI)

The `specs/` directory is the **source of truth** for AI agents:
- `specs/spec.md` — Requirements. Read this first.
- `specs/plan.md` — Execution phases and deliverables.
- `specs/todo.md` — **Always update this when a task is done.**

When specs/ is missing or outdated: create/update before implementing.

## File Structure Reference

```
.
├── infra/
│   ├── main.tf          # Provider + variables
│   ├── storage.tf       # GCS bucket
│   ├── security.tf      # Cloud Armor ← EDIT THIS for threat response
│   ├── compute.tf       # Cloud Run + IAM
│   ├── networking.tf    # LB + CDN + HTTPS
│   └── outputs.tf       # Terraform outputs
├── app/
│   ├── main.py          # FastAPI entrypoint
│   ├── services/        # Pure business logic (catalog.py)
│   ├── routers/         # API endpoints (datasets.py)
│   ├── templates/       # Jinja2 HTML templates
│   ├── static/          # CSS assets
│   ├── data/            # metadata.json (in-memory dataset store)
│   └── tests/           # pytest (30 tests, 100% pass required)
├── specs/               # SDD source of truth
├── .claude/             # Project-level Claude Code settings + hooks
├── .github/workflows/   # CI/CD (GitHub Actions)
├── .pre-commit-config.yaml
└── Makefile
```
