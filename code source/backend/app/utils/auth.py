"""Token authentication for the API (signed tokens + role rules)."""
import os
from typing import Optional

from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

API_PREFIX = "/api/v1"
TOKEN_MAX_AGE = 8 * 3600  # seconds

PUBLIC_POST_PATHS = {"/auth/login", "/auth/logout", "/admin/login"}
ADMIN_ONLY_PREFIXES = ("/admin", "/analytics")
PROFESSOR_PREFIXES = ("/professor-dashboard",)
READ_METHODS = {"GET", "HEAD"}


def _serializer() -> URLSafeTimedSerializer:
    """Build the token serializer from the app SECRET_KEY."""
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="auth-token")


def create_token(user) -> str:
    """Return a signed token carrying the user id and role."""
    return _serializer().dumps({"uid": user.id, "role": str(user.type)})


def verify_token(token: str, max_age: int = TOKEN_MAX_AGE) -> Optional[dict]:
    """Return the token payload, or None if it is invalid or expired."""
    try:
        return _serializer().loads(token, max_age=max_age)
    except (BadSignature, SignatureExpired):
        return None


def auth_enabled() -> bool:
    """Kill switch for demos: AUTH_ENABLED=false disables all checks."""
    return os.environ.get("AUTH_ENABLED", "true").strip().lower() not in {"false", "0", "no"}


def _matches(path: str, prefixes) -> bool:
    """Return True if path equals a prefix or lives under it."""
    return any(path == p or path.startswith(p + "/") for p in prefixes)


def check_request():
    """before_request hook: return an error response, or None to continue."""
    if not auth_enabled() or request.method == "OPTIONS":
        return None  # CORS preflight must never need a token

    path = request.path
    if path.startswith(API_PREFIX):
        path = path[len(API_PREFIX):]
    path = path.rstrip("/") or "/"

    if request.method == "POST" and path in PUBLIC_POST_PATHS:
        return None

    header = request.headers.get("Authorization", "")
    token = header[7:].strip() if header.startswith("Bearer ") else ""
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
