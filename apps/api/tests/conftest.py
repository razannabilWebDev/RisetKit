"""Shared test fixtures.

Set a deterministic environment before importing the application so cached
settings never depend on the developer's shell.
"""

from __future__ import annotations

import os

os.environ.setdefault("RISETKIT_ENV", "test")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from risetkit_api.main import app  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    """API client with middleware active but no database required."""
    with TestClient(app) as test_client:
        yield test_client
