"""
Import smoke tests (derived from the original ``test_phase1.py``).

Validates that all major backend modules can be imported successfully.
"""


def test_controller_imports():
    """All admin controllers can be imported."""
    from app.controllers.admin import (  # noqa: F401
        admin_controller,
        academic_session_controller,
        major_controller,
        classroom_controller,
        module_controller,
        element_controller,
        module_element_controller,
    )


def test_model_fields():
    """Core models expose the expected columns."""
    from app.models import (
        User, AcademicSession, Major, ModuleElement,
    )

    for attr in ("password", "created_at", "updated_at"):
        assert hasattr(User, attr), f"User missing {attr}"

    for attr in ("academic_year", "start_date", "end_date",
                 "created_by_admin_id", "created_at"):
        assert hasattr(AcademicSession, attr), \
            f"AcademicSession missing {attr}"

    for attr in ("description", "academic_year", "created_by_admin_id"):
        assert hasattr(Major, attr), f"Major missing {attr}"

    for attr in ("priority_level", "preferred_time_slot"):
        assert hasattr(ModuleElement, attr), \
            f"ModuleElement missing {attr}"


def test_controller_functions():
    """Admin and session controllers expose their main functions."""
    from app.controllers.admin import admin_controller

    for func in ("admin_login", "get_admin_dashboard", "get_admin_by_id"):
        assert hasattr(admin_controller, func), \
            f"admin_controller missing {func}"

    from app.controllers.admin import academic_session_controller

    for func in ("create_academic_session", "get_all_academic_sessions"):
        assert hasattr(academic_session_controller, func), \
            f"academic_session_controller missing {func}"

