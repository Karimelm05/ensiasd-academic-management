"""
Shared pytest fixtures for the ENSIASD Academic Management backend.

Provides an in-memory SQLite application instance and a test client
so that every test module can run without MySQL or a live server.
"""

import pytest
from werkzeug.security import generate_password_hash

from app import create_app, db as _db
from app.models import Admin, User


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


@pytest.fixture()
def auth_headers(client) -> dict[str, str]:
    """Authorization header of an admin account, obtained through the login route."""
    user = User(name="Admin", email="admin@tests.local",
                password=generate_password_hash("admin-pw"), type="admin")
    _db.session.add(user)
    _db.session.flush()
    _db.session.add(Admin(user_id=user.id))
    _db.session.commit()
    response = client.post("/api/v1/auth/login",
                           json={"email": "admin@tests.local", "password": "admin-pw"})
    return {"Authorization": f"Bearer {response.get_json()['token']}"}

