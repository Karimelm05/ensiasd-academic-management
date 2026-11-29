"""
Input validation utilities for ENSIASD Academic Management System.
Provides ValidationError and pure validator functions for email, positive integers,
date ranges, and required fields, as well as an application-level error handler.
"""
import re
from datetime import date, datetime
from typing import Any, Iterable, Tuple, Union
from flask import jsonify


class ValidationError(ValueError):
    """Raised when user input fails domain validation rules."""
    pass


# The local part allows accents and apostrophes: create_student builds emails from names.
EMAIL_REGEX = re.compile(
    r"^[\w.+'-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
)


def validate_email(value: Any, field_name: str = "email") -> str:
    """
    Validate that value is a non-empty string and has a valid email format.
    Returns the cleaned lowercase email string.
    Raises ValidationError if invalid.
    """
    if not isinstance(value, str):
        raise ValidationError(f"Invalid {field_name} format: expected string, got '{value}'")
    
    cleaned = value.strip().lower()
    if not cleaned or not EMAIL_REGEX.match(cleaned):
        raise ValidationError(f"Invalid {field_name} format: '{value}'")
    
    return cleaned


def validate_positive_int(value: Any, field_name: str = "value", allow_zero: bool = False) -> int:
    """
    Validate that value is or can be converted to an integer > 0 (or >= 0 if allow_zero=True).
    Rejects booleans, floats with fractions, non-digit strings, and negatives.
    Returns the validated integer.
    Raises ValidationError if invalid.
    """
    if isinstance(value, bool):
        raise ValidationError(f"{field_name} must be an integer, got boolean")
    
    try:
        # If float was passed in (e.g. 5.5), ensure no truncation happens silently
        if isinstance(value, float):
            if not value.is_integer():
                raise ValidationError(f"{field_name} must be a positive integer, got '{value}'")
            int_val = int(value)
        elif isinstance(value, str):
            cleaned = value.strip()
            int_val = int(cleaned)
        elif isinstance(value, int):
            int_val = value
        else:
            raise ValidationError(f"{field_name} must be a positive integer, got '{value}'")
    except (ValueError, TypeError):
        raise ValidationError(f"{field_name} must be a positive integer, got '{value}'")

    if allow_zero:
        if int_val < 0:
            raise ValidationError(f"{field_name} must be greater than or equal to 0, got {int_val}")
    else:
        if int_val <= 0:
            raise ValidationError(f"{field_name} must be a positive integer greater than 0, got {int_val}")

    return int_val


def validate_date_range(
    start: Union[str, date, datetime],
    end: Union[str, date, datetime],
    start_field: str = "start_date",
    end_field: str = "end_date",
    date_format: str = "%Y-%m-%d"
) -> Tuple[date, date]:
    """
    Validate that start and end dates are valid and start is strictly before end.
    Accepts date, datetime, or 'YYYY-MM-DD' formatted strings.
    Returns (start_date, end_date) as datetime.date objects.
    Raises ValidationError if invalid or if start >= end.
    """
    def parse_d(val: Union[str, date, datetime], field: str) -> date:
        if isinstance(val, datetime):
            return val.date()
        if isinstance(val, date):
            return val
        if isinstance(val, str):
            try:
                return datetime.strptime(val.strip(), date_format).date()
            except ValueError:
                raise ValidationError(f"{field} has invalid date format '{val}'. Expected {date_format}")
        raise ValidationError(f"{field} must be a date or date string, got {type(val).__name__}")

    start_d = parse_d(start, start_field)
    end_d = parse_d(end, end_field)

    if start_d >= end_d:
        raise ValidationError(f"{start_field} ({start_d}) must be before {end_field} ({end_d})")

    return start_d, end_d


def validate_required(data: dict, fields: Iterable[str]) -> dict:
    """
    Validate that all required fields exist in data and are not None or blank strings.
    Returns data if valid.
    Raises ValidationError if any field is missing or empty.
    """
    if not isinstance(data, dict):
        raise ValidationError("Request payload must be a JSON object")

    missing = []
    for f in fields:
        if f not in data:
            missing.append(f)
        else:
            val = data[f]
            if val is None or (isinstance(val, str) and not val.strip()):
                missing.append(f)

    if missing:
        raise ValidationError(f"Missing required field(s): {', '.join(missing)}")

    return data


def register_error_handlers(app):
    """
    Register application error handlers for domain validation exceptions.
    Ensures any uncaught ValidationError returns a 400 JSON response.
    """
    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return jsonify({"error": str(error)}), 400
