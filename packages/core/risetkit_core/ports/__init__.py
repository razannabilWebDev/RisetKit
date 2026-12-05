"""Ports: interfaces the outer layers implement (repositories, sources)."""

from risetkit_core.ports.repositories import PaperRepository, ProjectRepository

__all__ = ["PaperRepository", "ProjectRepository"]
