"""Tests for token authentication and role rules on the API (T01)."""
from __future__ import annotations

import pytest
from flask import Flask
from flask.testing import FlaskClient
from werkzeug.security import generate_password_hash

from app import db
from app.models import Admin, Student, User
from app.utils.auth import create_token, verify_token

PASSWORD = "correct-horse"
MAJORS = "/api/v1/majors"


def _make_user(email: str, role: str) -> User:
    """Create a user of the given role (plus its Admin/Student row)."""
    user = User(
        name=email.split("@")[0],
        email=email,
        password=generate_password_hash(PASSWORD),
        type=role,
    )
    db.session.add(user)
    db.session.flush()
    if role == "admin":
        db.session.add(Admin(user_id=user.id, department="IT"))
    elif role == "student":
        db.session.add(Student(user_id=user.id, student_number=f"S-{user.id}"))
    db.session.commit()
    return user


@pytest.fixture(autouse=True)
def _auth_on(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make sure the kill switch from the developer's shell does not leak in."""
    monkeypatch.setenv("AUTH_ENABLED", "true")


@pytest.fixture()
def admin(app: Flask) -> User:
    """An admin user."""
    return _make_user("admin@test.ma", "admin")


@pytest.fixture()
def student(app: Flask) -> User:
    """A student user."""
    return _make_user("student@test.ma", "student")


def _login(client: FlaskClient, email: str, password: str = PASSWORD):
    """POST /auth/login and return the response."""
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def _bearer(token: str) -> dict[str, str]:
    """Build the Authorization header the frontend sends."""
    return {"Authorization": f"Bearer {token}"}


def test_good_login_returns_token(client: FlaskClient, admin: User) -> None:
    """A good login returns a token that decodes to the user id and role."""
    res = _login(client, "admin@test.ma")
    assert res.status_code == 200
    body = res.get_json()
    assert body["role"] == "admin"
    assert body["admin"]["user_id"] == admin.id  # existing keys are still there
    assert verify_token(body["token"]) == {"uid": admin.id, "role": "admin"}


def test_wrong_password_is_401(client: FlaskClient, admin: User) -> None:
    """A wrong password gives 401 and no token."""
    res = _login(client, "admin@test.ma", "wrong")
    assert res.status_code == 401
    assert "token" not in res.get_json()


def test_admin_login_route_returns_token(client: FlaskClient, admin: User) -> None:
    """The second login door, POST /admin/login, also returns a token."""
    res = client.post("/api/v1/admin/login", json={"email": "admin@test.ma", "password": PASSWORD})
    assert res.status_code == 200
    assert verify_token(res.get_json()["token"])["role"] == "admin"


def test_no_token_is_401(client: FlaskClient) -> None:
    """A protected route without a token gives 401 with the agreed message."""
    res = client.get(MAJORS)
    assert res.status_code == 401
    assert res.get_json() == {"error": "Authentication required"}


def test_bad_token_is_401(client: FlaskClient) -> None:
    """A forged or garbled token gives 401."""
    assert client.get(MAJORS, headers=_bearer("not-a-real-token")).status_code == 401


def test_any_role_can_read(client: FlaskClient, app: Flask, student: User) -> None:
    """A logged-in student can GET a normal route."""
    res = client.get(MAJORS, headers=_bearer(create_token(student)))
    assert res.status_code not in (401, 403)


def test_student_token_on_post_is_403(client: FlaskClient, app: Flask, student: User) -> None:
    """A student cannot write (every POST/PUT/DELETE is admin only)."""
    res = client.post(MAJORS, json={"name": "X"}, headers=_bearer(create_token(student)))
    assert res.status_code == 403


def test_student_token_on_admin_get_is_403(client: FlaskClient, app: Flask, student: User) -> None:
    """/admin/* is admin only, even for GET."""
    res = client.get("/api/v1/admin/dashboard", headers=_bearer(create_token(student)))
    assert res.status_code == 403


def test_student_token_on_professor_dashboard_is_403(
    client: FlaskClient, app: Flask, student: User
) -> None:
    """/professor-dashboard/* is for professors and admins only."""
    res = client.get("/api/v1/professor-dashboard/1/stats", headers=_bearer(create_token(student)))
    assert res.status_code == 403


def test_admin_token_on_post_passes(client: FlaskClient, admin: User) -> None:
    """An admin token on a POST is neither 401 nor 403 (the route itself answers)."""
    token = _login(client, "admin@test.ma").get_json()["token"]
    res = client.post(MAJORS, json={"name": "Génie Logiciel"}, headers=_bearer(token))
    assert res.status_code not in (401, 403)


def test_options_preflight_without_token_is_not_401(client: FlaskClient) -> None:
    """The browser's CORS preflight never carries a token and must not be blocked."""
    res = client.options(
        MAJORS,
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert res.status_code not in (401, 403)


def test_health_stays_open(client: FlaskClient) -> None:
    """/health lives in the main blueprint and needs no token."""
    assert client.get("/health").status_code not in (401, 403)


def test_auth_disabled_lets_requests_through(
    client: FlaskClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AUTH_ENABLED=false (demo kill switch) disables every check."""
    monkeypatch.setenv("AUTH_ENABLED", "false")
    assert client.get(MAJORS).status_code not in (401, 403)
    assert client.post(MAJORS, json={"name": "Y"}).status_code not in (401, 403)
