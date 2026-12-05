"""Tests for the public health contract and foundation behaviour."""

from __future__ import annotations

from fastapi.testclient import TestClient
from risetkit_api import __version__
from risetkit_api.schemas.health import ServiceStatus


def test_root_health_is_live(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "risetkit-api",
        "version": __version__,
    }


def test_versioned_health_has_typed_contract(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["service"] == "risetkit-api"
    assert body["version"] == __version__
    assert body["environment"] == "test"
    assert body["status"] in {s.value for s in ServiceStatus}
    assert body["database"] in {s.value for s in ServiceStatus}


def test_request_id_is_echoed(client: TestClient) -> None:
    response = client.get("/api/v1/health", headers={"X-Request-ID": "test-req-123"})
    assert response.status_code == 200
    assert response.headers["x-request-id"] == "test-req-123"
    assert response.json()["request_id"] == "test-req-123"


def test_request_id_is_generated_when_absent(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.headers["x-request-id"]
