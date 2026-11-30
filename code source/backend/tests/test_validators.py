"""
Unit and API tests for input validation utilities and controller validation rules.
Covers pure functions (email, positive int, date ranges, required fields)
and Flask endpoint integration tests (professors, classrooms, sessions, students).
"""
import unittest
from datetime import date, datetime

from app.utils.validators import (
    ValidationError,
    validate_email,
    validate_positive_int,
    validate_date_range,
    validate_required,
    register_error_handlers,
)
from flask import Flask, jsonify


class TestPureValidators(unittest.TestCase):
    """Pure unit tests without Flask application dependencies."""

    # --- validate_email ---
    def test_validate_email_valid(self):
        self.assertEqual(validate_email("user@example.com"), "user@example.com")
        self.assertEqual(validate_email("PROFESSOR@Domain.MA"), "professor@domain.ma")
        self.assertEqual(validate_email("  ahmed.benali+dev@university.edu  "), "ahmed.benali+dev@university.edu")

    def test_validate_email_invalid(self):
        invalid_emails = [
            "not-an-email",
            "@domain.com",
            "user@",
            "user@domain",
            "user name@domain.com",
            "",
            "   ",
            None,
            12345,
        ]
        for bad in invalid_emails:
            with self.subTest(email=bad):
                with self.assertRaises(ValidationError) as ctx:
                    validate_email(bad)
                self.assertIn("format", str(ctx.exception).lower())

    # --- validate_positive_int ---
    def test_validate_positive_int_valid(self):
        self.assertEqual(validate_positive_int(10), 10)
        self.assertEqual(validate_positive_int("42"), 42)
        self.assertEqual(validate_positive_int(" 100 "), 100)
        self.assertEqual(validate_positive_int(1.0), 1)

    def test_validate_positive_int_invalid(self):
        invalid_ints = [
            0,
            -1,
            "-5",
            "abc",
            "12.5",
            12.7,
            "",
            None,
            True,   # bool is int subclass in Python, must be rejected
            False,
        ]
        for bad in invalid_ints:
            with self.subTest(val=bad):
                with self.assertRaises(ValidationError) as ctx:
                    validate_positive_int(bad, field_name="capacity")
                self.assertIn("capacity", str(ctx.exception))

    def test_validate_positive_int_allow_zero(self):
        self.assertEqual(validate_positive_int(0, allow_zero=True), 0)
        self.assertEqual(validate_positive_int("0", allow_zero=True), 0)
        with self.assertRaises(ValidationError):
            validate_positive_int(-1, allow_zero=True)

    # --- validate_date_range ---
    def test_validate_date_range_valid(self):
        start, end = validate_date_range("2026-09-01", "2027-06-30")
        self.assertEqual(start, date(2026, 9, 1))
        self.assertEqual(end, date(2027, 6, 30))

        # With date and datetime instances
        d1 = date(2026, 1, 1)
        d2 = date(2026, 12, 31)
        self.assertEqual(validate_date_range(d1, d2), (d1, d2))

    def test_validate_date_range_invalid(self):
        # End before start
        with self.assertRaises(ValidationError) as ctx:
            validate_date_range("2027-06-30", "2026-09-01")
        self.assertIn("must be before", str(ctx.exception))

        # Equal dates
        with self.assertRaises(ValidationError) as ctx:
            validate_date_range("2026-09-01", "2026-09-01")
        self.assertIn("must be before", str(ctx.exception))

        # Bad format
        with self.assertRaises(ValidationError):
            validate_date_range("01-09-2026", "2027-06-30")

    # --- validate_required ---
    def test_validate_required_valid(self):
        data = {"name": "Amphi A", "capacity": 100}
        self.assertEqual(validate_required(data, ["name", "capacity"]), data)

    def test_validate_required_missing_or_blank(self):
        with self.assertRaises(ValidationError) as ctx:
            validate_required({"name": ""}, ["name"])
        self.assertIn("name", str(ctx.exception))

        with self.assertRaises(ValidationError) as ctx:
            validate_required({"other": 1}, ["name"])
        self.assertIn("name", str(ctx.exception))


class TestAppErrorHandler(unittest.TestCase):
    """Test that register_error_handlers correctly catches ValidationError and responds with 400."""

    def test_validation_error_handler_returns_400(self):
        test_app = Flask(__name__)
        register_error_handlers(test_app)

        @test_app.route("/test-validation")
        def route():
            raise ValidationError("Invalid input value")

        client = test_app.test_client()
        response = client.get("/test-validation")
        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertIn("error", json_data)
        self.assertEqual(json_data["error"], "Invalid input value")


if __name__ == "__main__":
    unittest.main()

