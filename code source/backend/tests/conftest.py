import os
import pytest

# Use SQLite for tests so we don't need a MySQL server or driver
os.environ.setdefault('TEST_DATABASE_URL', 'sqlite://')

from app import create_app


@pytest.fixture
def app():
    """Create a Flask application configured for testing."""
    app = create_app('testing')
    yield app


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()
