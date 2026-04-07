# Release Notes — v1.0.0

## Overview

**gcp-opendata-catalog** is a production-ready OSS template for deploying secure, fast, and cost-effective open data catalogs on Google Cloud Platform. Designed for minimal operations teams or solo developers, this template combines serverless architecture, infrastructure-as-code, and security best practices to deliver large datasets (CSVs, XLSX, JSON) at scale.

**Key Promise**: Deploy a fully-secured data catalog with automatic threat protection and CDN caching in **one command** (`make deploy-all`).

---

## Features

### 🚀 Serverless Architecture
- **Cloud Run** for stateless, auto-scaling app tier
- **DB-less design**: In-memory JSON search eliminates database connection limits and cold-start penalties
- **Cloud CDN**: Automatic caching for static responses
- **Global Load Balancer**: Anycast IP, automatic failover, built-in DDoS mitigation

### 🔒 Security-First Design
- **Cloud Armor WAF**: Rate limiting (100 req/min per IP), Log4Shell protection, malicious scanner blocking
- **Threat Response via IaC**: Edit `infra/security.tf` → `make deploy-infra` to respond to attacks in minutes (no console clicking)
- **Automatic compliance scanning**: `checkov` validates all Terraform against GCP/ISO 27001 policies
- **Pre-commit hooks**: Detects hardcoded secrets, API keys, and GCP credentials before commit

### 📚 AI-Driven Development
- **`.claude/` settings**: Full Claude Code integration for autonomous AI-assisted feature development
- **Specification-Driven Development (SDD)**: `specs/` directory tracks requirements, plans, and progress
- **Smart hooks**: PostToolUse (auto-test), PreToolUse (dangerous command blocking), Stop (session handoff)
- **Product documentation sync**: `/sync-docs` skill auto-updates docs when code changes

### 📖 Professional Documentation
- **6 product documents**: Requirements, Architecture, API Spec (OpenAPI 3.1), Data Schema, Security, Operations
- **Mapping index**: Cross-references between docs and code files
- **Interactive skill**: `/sync-docs` keeps documentation synchronized with code changes

### ✅ Quality Assurance
- **100% test pass rate**: 30 pytest tests covering API endpoints, search logic, and UI
- **Automated formatting**: ruff, terraform fmt, Prettier (via pre-commit)
- **CI/CD pipeline**: GitHub Actions validates every push (Python + Terraform checks)

---

## Getting Started

### Prerequisites
- Python 3.12+
- Terraform 1.6+
- Google Cloud CLI (gcloud)
- Git + pre-commit

### Setup (5 minutes)

```bash
# Clone
git clone https://github.com/otomamaYuY/gcp-opendata-catalog.git
cd gcp-opendata-catalog

# Install dependencies
make install-dev

# Run locally
make dev-app
# → Open http://localhost:8000

# Test
make test
```

### Deploy to GCP

```bash
# Authenticate
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Configure
cp infra/terraform.tfvars.example infra/terraform.tfvars
# Edit terraform.tfvars with your project_id, region, domain (optional)

# Deploy
make deploy-all

# Verify
make verify-lb
```

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Web Framework** | FastAPI 0.110+ |
| **Language** | Python 3.12 |
| **Frontend** | Jinja2 templates, accessible CSS |
| **Testing** | pytest, httpx |
| **Infrastructure** | Terraform 1.6+ |
| **Compute** | Google Cloud Run (serverless) |
| **Storage** | Google Cloud Storage (GCS) |
| **Security** | Cloud Armor WAF, checkov IaC scanning |
| **CDN** | Google Cloud CDN |
| **Load Balancing** | Global Load Balancer |
| **CI/CD** | GitHub Actions |
| **Code Quality** | ruff, pre-commit, gitleaks |

---

## What's Included

- ✅ FastAPI app with in-memory search (no database)
- ✅ Terraform IaC for full GCP infrastructure
- ✅ Cloud Armor WAF with threat-response playbook
- ✅ 30 unit + integration tests (100% pass)
- ✅ GitHub Actions CI/CD pipeline
- ✅ 6 product documents (requirements, design, API, security, operations)
- ✅ Claude Code integration for AI-assisted development
- ✅ Pre-commit security hooks (gitleaks, detect-private-key, checkov)
- ✅ Makefile with 10+ commands for dev, test, deploy, verify

---

## Quick Reference

### Local Development
```bash
make dev-app      # Start dev server (http://localhost:8000)
make test         # Run pytest
make format       # Auto-format (ruff + terraform fmt)
make lint         # Security checks (pre-commit hooks)
```

### Deployment
```bash
make init-infra   # First-time Terraform setup
make deploy-all   # Full deploy (infra + app)
make deploy-infra # Update infrastructure only
make deploy-app   # Update app only
make verify-lb    # Test health endpoint
```

### Threat Response
```bash
# Edit infra/security.tf to add IP blocks, adjust rate limits, etc.
# Then run:
make deploy-infra  # Applies changes immediately
```

---

## Documentation

- **[README.md](./README.md)** — Quick start, architecture overview, commands
- **[docs/requirements.md](./docs/requirements.md)** — Functional & non-functional requirements (IEEE 830)
- **[docs/architecture.md](./docs/architecture.md)** — System design & architecture decisions (IEEE 1016)
- **[docs/api-spec.md](./docs/api-spec.md)** — API endpoints & data models (OpenAPI 3.1)
- **[docs/data-schema.md](./docs/data-schema.md)** — Metadata schema & dataset management
- **[docs/security.md](./docs/security.md)** — Threat model, controls, incident response (ISO 27001)
- **[docs/operations.md](./docs/operations.md)** — Deployment, monitoring, maintenance (ITIL)
- **[CLAUDE.md](./CLAUDE.md)** — AI development guidelines & hooks
- **[infra/CLAUDE.md](./infra/CLAUDE.md)** — Terraform-specific guidelines & threat playbook

---

## License

MIT License — See [LICENSE](./LICENSE) for details.

---

## Contributing

This is an OSS template. Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/xyz`)
3. Make changes & ensure `make test && make lint` passes
4. Commit with clear messages
5. Push & open a pull request

---

## Support & Feedback

- **Issues**: Report bugs or request features via [GitHub Issues](https://github.com/otomamaYuY/gcp-opendata-catalog/issues)
- **Documentation**: Check [docs/](./docs/) for detailed guides
- **AI Development**: See [CLAUDE.md](./CLAUDE.md) for Claude Code setup

---

## Roadmap (Future Releases)

- [ ] Signed dataset URLs (GCS pre-signed URLs)
- [ ] Cloud Monitoring alerting
- [ ] Custom domain auto-provisioning
- [ ] Dataset versioning & history
- [ ] Advanced search filters (date range, size range, etc.)

---

**Ready to deploy secure, scalable open data? Start with `make install-dev` → `make dev-app`! 🚀**
