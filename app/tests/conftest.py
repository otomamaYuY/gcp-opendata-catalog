"""Shared pytest fixtures."""

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture(scope="session")
def client():
    """TestClient with lifespan (startup/shutdown) triggered."""
    with TestClient(app) as c:
        yield c
