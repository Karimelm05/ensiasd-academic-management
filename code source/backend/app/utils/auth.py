"""Token authentication for the API (signed tokens + role rules).

Login returns a token signed with ``SECRET_KEY`` (itsdangerous). The API
blueprint calls :func:`check_request` before every request; it lets CORS
preflights and the login/logout routes through, then checks the token and
the caller's role.
"""
from __future__ import annotations

import os
from typing import TYPE_CHECKING, Iterable

from flask import Response, current_app, g, jsonify, request
from itsdangerous import BadSignature, URLSafeTimedSerializer

if TYPE_CHECKING:
    from app.models import User

API_PREFIX = "/api/v1"
TOKEN_MAX_AGE = 8 * 3600  # seconds
TOKEN_SALT = "auth-token"

PUBLIC_POST_PATHS = {"/auth/login", "/auth/logout", "/admin/login"}
ADMIN_ONLY_PREFIXES = ("/admin", "/analytics")
PROFESSOR_PREFIXES = ("/professor-dashboard",)
READ_METHODS = {"GET", "HEAD"}


def _serializer() -> URLSafeTimedSerializer:
    """Build the token serializer from the app SECRET_KEY."""
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt=TOKEN_SALT)


def create_token(user: User) -> str:
    """Return a signed token carrying the user id and role."""
    return _serializer().dumps({"uid": user.id, "role": str(user.type)})


def verify_token(token: str, max_age: int = TOKEN_MAX_AGE) -> dict | None:
    """Return the token payload, or None if it is invalid or expired.

    ``SignatureExpired`` is a subclass of ``BadSignature``, so both cases
    are covered by the same except clause.
    """
    try:
        payload = _serializer().loads(token, max_age=max_age)
    except BadSignature:
        return None
    return payload if isinstance(payload, dict) else None


def auth_enabled() -> bool:
    """Kill switch for demos: AUTH_ENABLED=false disables all checks."""
    value = os.environ.get("AUTH_ENABLED", "true")
    return value.strip().lower() not in {"false", "0", "no"}


def _matches(path: str, prefixes: Iterable[str]) -> bool:
    """Return True if path equals a prefix or lives under it."""
    return any(path == p or path.startswith(p + "/") for p in prefixes)


def _bearer_token() -> str:
    """Return the token from ``Authorization: Bearer <token>``, or ''."""
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    return token.strip() if scheme.lower() == "bearer" else ""


def _api_path() -> str:
    """Return the request path without the /api/v1 prefix or trailing slash."""
    path = request.path
    if path.startswith(API_PREFIX):
        path = path[len(API_PREFIX):]
    return path.rstrip("/") or "/"


def check_request() -> tuple[Response, int] | None:
    """before_request hook: return an error response, or None to continue.

    Rules, in order:
      1. AUTH_ENABLED=false or OPTIONS (CORS preflight): allowed.
      2. POST /auth/login, /auth/logout, /admin/login: allowed.
      3. no valid token: 401.
      4. /admin/*, /analytics/*: admin only, else 403.
      5. /professor-dashboard/*: professor or admin, else 403.
      6. any write method (POST, PUT, PATCH, DELETE): admin only, else 403.
      7. other GETs: any logged-in role.
    """
    if not auth_enabled() or request.method == "OPTIONS":
        return None  # CORS preflight must never need a token

    path = _api_path()
    if request.method == "POST" and path in PUBLIC_POST_PATHS:
        return None

    token = _bearer_token()
    payload = verify_token(token) if token else None
    if payload is None:
        return jsonify({"error": "Authentication required"}), 401
    g.current_user = payload

    role = payload.get("role")
    forbidden = (jsonify({"error": "Forbidden"}), 403)
    if _matches(path, ADMIN_ONLY_PREFIXES) and role != "admin":
        return forbidden
    if _matches(path, PROFESSOR_PREFIXES) and role not in {"professor", "admin"}:
        return forbidden
    if request.method not in READ_METHODS and role != "admin":
        return forbidden  # every write route is an admin route
    return None
