"""
Pytest configuration and shared fixtures for the backend test suite.
Provides an in-memory SQLite database application context and test client.
"""
import os
import pytest

# Ensure tests use in-memory SQLite by default
os.environ['TEST_DATABASE_URL'] = 'sqlite:///:memory:'

from app import create_app, db as _db


@pytest.fixture()
def app():
    """Create an application instance configured for testing."""
    test_app = create_app('testing')
    with test_app.app_context():
        _db.create_all()
        yield test_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    """A Flask test client bound to the test application."""
    return app.test_client()
