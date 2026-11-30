"""Safety checks on the test configuration."""

import importlib
from pathlib import Path

import pytest

import app as app_package
import config


def test_testing_database_ignores_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """The suite drops tables, so it must never follow a database URL from the environment."""
    monkeypatch.setenv("TEST_DATABASE_URL", "sqlite:///developer.db")
    reloaded = importlib.reload(config)
    assert reloaded.TestingConfig.SQLALCHEMY_DATABASE_URI == "sqlite:///:memory:"


@pytest.mark.parametrize("public_key", [
    "your-secret-key",
    "your-secret-key-here",
    "a-hard-to-guess-string",
    "a-super-secret-key-that-is-long-and-random",
])
def test_public_secret_key_is_refused(monkeypatch: pytest.MonkeyPatch, public_key: str) -> None:
    """A key printed in the repository would let anyone sign an admin token."""
    monkeypatch.setattr(app_package.config["development"], "SECRET_KEY", public_key)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        app_package.create_app("development")


def test_private_secret_key_is_accepted(monkeypatch: pytest.MonkeyPatch) -> None:
    """A key chosen by the developer starts the app."""
    monkeypatch.setattr(app_package.config["development"], "SECRET_KEY", "0f" * 32)
    assert app_package.create_app("development").config["SECRET_KEY"] == "0f" * 32


def test_example_env_file_ships_no_secret_key() -> None:
    """Copying .env.example unchanged must stop the app instead of using a shared key."""
    example = (Path(config.__file__).parent / ".env.example").read_text()
    assert "SECRET_KEY=''" in example.splitlines()
