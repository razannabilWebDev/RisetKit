"""API tests for project CRUD and project-scoped paper saving.

Uses in-memory fake repositories through dependency overrides, so tests are
deterministic and require no PostgreSQL.
"""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from risetkit_api.dependencies import get_paper_service, get_project_service
from risetkit_api.main import app
from risetkit_core.application import PaperService, ProjectService
from risetkit_core.domain.paper import Paper, PaperMetadata, is_probable_duplicate
from risetkit_core.domain.project import ResearchProject
from risetkit_core.ports.repositories import PaperRepository, ProjectRepository


class FakeProjectRepository(ProjectRepository):
    def __init__(self) -> None:
        self.items: dict[UUID, ResearchProject] = {}

    def add(self, project: ResearchProject) -> ResearchProject:
        self.items[project.id] = project
        return project

    def get(self, project_id: UUID) -> ResearchProject | None:
        return self.items.get(project_id)

    def list(self, limit: int, offset: int) -> Sequence[ResearchProject]:
        return list(self.items.values())[offset : offset + limit]

    def update(self, project: ResearchProject) -> ResearchProject:
        self.items[project.id] = project
        return project

    def delete(self, project_id: UUID) -> bool:
        return self.items.pop(project_id, None) is not None


class FakePaperRepository(PaperRepository):
    def __init__(self) -> None:
        self.items: dict[UUID, dict[UUID, Paper]] = {}

    def add(self, paper: Paper, project_id: UUID, notes: str = "") -> Paper:
        self.items.setdefault(project_id, {})[paper.id] = paper
        return paper

    def get_for_project(self, project_id: UUID, paper_id: UUID) -> Paper | None:
        return self.items.get(project_id, {}).get(paper_id)

    def list_for_project(
        self, project_id: UUID, limit: int, offset: int
    ) -> Sequence[Paper]:
        return list(self.items.get(project_id, {}).values())[offset : offset + limit]

    def delete_from_project(self, project_id: UUID, paper_id: UUID) -> bool:
        return self.items.get(project_id, {}).pop(paper_id, None) is not None

    def find_duplicate(self, project_id: UUID, metadata: PaperMetadata) -> Paper | None:
        for paper in self.items.get(project_id, {}).values():
            if is_probable_duplicate(metadata, paper):
                return paper
        return None


@pytest.fixture
def client() -> TestClient:
    projects = FakeProjectRepository()
    papers = FakePaperRepository()

    def project_service() -> ProjectService:
        return ProjectService(projects)

    def paper_service() -> PaperService:
        return PaperService(papers, projects)

    app.dependency_overrides[get_project_service] = project_service
    app.dependency_overrides[get_paper_service] = paper_service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_create_and_read_project(client: TestClient) -> None:
    response = client.post(
        "/api/v1/projects",
        json={"name": "My Review", "locale": "id", "research_question": "RQ?"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "My Review"
    assert data["locale"] == "id"
    assert UUID(data["id"])

    got = client.get(f"/api/v1/projects/{data['id']}")
    assert got.status_code == 200
    assert got.json()["research_question"] == "RQ?"


def test_project_invalid_locale_rejected(client: TestClient) -> None:
    response = client.post("/api/v1/projects", json={"name": "X", "locale": "fr"})
    assert response.status_code == 422


def test_update_and_delete_project(client: TestClient) -> None:
    created = client.post("/api/v1/projects", json={"name": "Temp"}).json()
    patched = client.patch(
        f"/api/v1/projects/{created['id']}", json={"name": "Renamed"}
    )
    assert patched.status_code == 200
    assert patched.json()["name"] == "Renamed"

    assert client.delete(f"/api/v1/projects/{created['id']}").status_code == 204
    assert client.get(f"/api/v1/projects/{created['id']}").status_code == 404


def test_save_paper_then_detect_duplicate(client: TestClient) -> None:
    project = client.post("/api/v1/projects", json={"name": "Papers"}).json()
    payload = {
        "title": "A Study",
        "source": "openalex",
        "source_id": "W1",
        "doi": "https://doi.org/10.1000/ABC",
        "authors": ["A. Author"],
        "year": 2024,
    }
    first = client.post(f"/api/v1/projects/{project['id']}/papers", json=payload)
    assert first.status_code == 201
    assert first.json()["created"] is True
    assert first.json()["duplicate"] is False

    duplicate_payload = {**payload, "doi": "10.1000/abc", "title": "  a study  "}
    second = client.post(
        f"/api/v1/projects/{project['id']}/papers", json=duplicate_payload
    )
    assert second.status_code == 201
    assert second.json()["created"] is False
    assert second.json()["duplicate"] is True
    assert second.json()["paper"]["id"] == first.json()["paper"]["id"]

    listed = client.get(f"/api/v1/projects/{project['id']}/papers")
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_paper_save_to_missing_project_returns_404(client: TestClient) -> None:
    response = client.post(
        f"/api/v1/projects/{uuid4()}/papers",
        json={"title": "X", "source": "openalex", "source_id": "W1"},
    )
    assert response.status_code == 404


def test_remove_project_paper(client: TestClient) -> None:
    project = client.post("/api/v1/projects", json={"name": "P"}).json()
    saved = client.post(
        f"/api/v1/projects/{project['id']}/papers",
        json={"title": "Doc", "source": "crossref", "source_id": "10.1/x"},
    ).json()
    paper_id = saved["paper"]["id"]
    assert (
        client.delete(f"/api/v1/projects/{project['id']}/papers/{paper_id}").status_code
        == 204
    )
    assert client.get(f"/api/v1/projects/{project['id']}/papers").json() == []
