# App Guidelines (FastAPI / Python)

> Loaded automatically when working in `app/`. Root rules apply too — see `../CLAUDE.md`.

## Architecture
- **Entrypoint**: `main.py` — FastAPI app, mounts static files and routers.
- **Business logic**: `services/catalog.py` — pure functions, no side effects, no mutation.
- **API routes**: `routers/datasets.py` — thin layer, delegates to services.
- **Data**: `data/metadata.json` — loaded once at startup, searched in memory.

## Test Rules
- Tests live in `tests/`. Run with `cd app && python -m pytest tests/ -v`.
- **100% pass rate required** before any commit.
- Add a test for every new function or endpoint — TDD preferred (test first).
- Use `conftest.py` fixtures; never call real GCS from tests.

## Python Conventions
- **No mutation**: always return new objects, never modify in place.
- Functions under 50 lines; files under 800 lines.
- Validate all inputs at route boundaries; trust internal service functions.
- Use `ruff` for formatting and linting (runs automatically on commit).

## Local Dev
```bash
cd app && uvicorn main:app --reload   # or: make dev-app from project root
```
