"""Unit tests for framework-free core rules."""

from __future__ import annotations

import pytest
from risetkit_core.config.settings import Settings
from risetkit_core.domain import ResearchProject


def test_project_requires_a_name() -> None:
    with pytest.raises(ValueError, match="must not be empty"):
        ResearchProject(name="   ")


def test_project_trims_name_and_defaults_to_en() -> None:
    project = ResearchProject(name="  Literature Review  ")
    assert project.name == "Literature Review"
    assert project.locale == "en"
    assert project.id.version == 4


def test_project_rejects_unsupported_locale() -> None:
    with pytest.raises(ValueError, match="Unsupported locale"):
        ResearchProject(name="Valid", locale="fr")


def test_project_rename_updates_timestamp(monkeypatch: pytest.MonkeyPatch) -> None:
    project = ResearchProject(name="Old")
    before = project.updated_at
    project.touch()
    project.rename("New")
    assert project.name == "New"
    assert project.updated_at >= before


def test_settings_reject_invalid_locale(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RISETKIT_DEFAULT_LOCALE", "de")
    with pytest.raises(ValueError, match="RISETKIT_DEFAULT_LOCALE"):
        Settings()
