from flask import request
import json


def parse_request_json():
    """Safely parse JSON from request.

    Behavior:
    - If request.get_json(silent=True) returns data, use it.
    - Else, try to parse raw request.data as JSON.
    - Else, fall back to form data.

    Returns a dict (possibly empty) and never raises a 415.
    """
    # Prefer Flask's JSON parser
    data = request.get_json(silent=True)
    if data is not None:
        return data

    # Try to parse raw body if present
    raw = None
    try:
        raw = request.get_data(cache=True)
    except Exception:
        raw = None

    if raw:
        try:
            decoded = raw.decode('utf-8') if isinstance(raw, (bytes, bytearray)) else raw
            parsed = json.loads(decoded)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass

    # Fall back to form data
    try:
        form = request.form.to_dict()
        return form or {}
    except Exception:
        return {}
