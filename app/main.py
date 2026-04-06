"""Open Data Catalog — FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from routers import datasets as datasets_router
from services.catalog import load_metadata, search_datasets

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

METADATA_FILE = "data/metadata.json"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load metadata into memory on startup."""
    try:
        data = load_metadata(METADATA_FILE)
        datasets_router.set_store(data)
        logger.info("Loaded %d datasets into memory.", len(data))
    except Exception:
        logger.exception("Failed to load metadata file: %s", METADATA_FILE)
    yield


app = FastAPI(
    title="Open Data Catalog API",
    description="A modern, DB-less open data catalog. High-speed in-memory search.",
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(datasets_router.router)


@app.get("/health")
async def health() -> dict:
    """Load balancer health check endpoint."""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
async def index(
    request: Request,
    q: str | None = Query(default=None),
    tags: list[str] | None = Query(default=None),
    format: str | None = Query(default=None),
) -> HTMLResponse:
    """Render the main catalog UI with optional search filters."""
    results = search_datasets(
        datasets_router._dataset_store, query=q, tags=tags, format=format
    )
    return templates.TemplateResponse(
        request,
        "index.html",
        {"datasets": results, "q": q, "tags": tags, "format": format},
    )
