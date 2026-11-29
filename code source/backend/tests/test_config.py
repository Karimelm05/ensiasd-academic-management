"""Safety checks on the test configuration."""

import importlib

import pytest

import config


def test_testing_database_ignores_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """The suite drops tables, so it must never follow a database URL from the environment."""
    monkeypatch.setenv("TEST_DATABASE_URL", "sqlite:///developer.db")
    reloaded = importlib.reload(config)
    assert reloaded.TestingConfig.SQLALCHEMY_DATABASE_URI == "sqlite:///:memory:"
