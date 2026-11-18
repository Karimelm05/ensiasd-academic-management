"""
Shared pytest fixtures for the ENSIASD Academic Management backend.

Provides an in-memory SQLite application instance and a test client
so that every test module can run without MySQL or a live server.
"""

import pytest
from app import create_app, db as _db


@pytest.fixture()
def app():
    """Create an application instance configured for testing.

    Uses SQLite in-memory (see ``TestingConfig`` in config.py) so tests
    are fast, isolated, and need no external database.
    """
    app = create_app("testing")
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    """A Flask test client bound to the test application."""
    return app.test_client()

