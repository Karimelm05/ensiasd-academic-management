"""
API Routes
This module registers all API routes and blueprints
"""
from flask import Blueprint

# Import modular route blueprints
from app.routes.user_routes import user_bp
from app.routes.admin import (
    admin_bp,
    academic_session_bp,
    major_bp,
    classroom_bp,
    module_bp,
    element_bp,
    module_element_bp,
    professor_type_bp,
    professor_bp,
    professor_availability_bp,
    student_bp,
    teaching_assignment_bp,
    scheduling_constraint_bp,
    timetable_generation_bp,
    event_bp,
    event_schedule_bp,
)
from app.routes.professor_dashboard_routes import professor_dashboard_bp
from app.routes.auth_routes import auth_bp
from app.routes.admin.analytics_routes import analytics_bp
from app.utils.auth import check_request

# Create main API blueprint
api = Blueprint('api', __name__)


@api.before_request
def require_authentication():
    """Run the token and role checks before every API request."""
    return check_request()

# Register all sub-blueprints
api.register_blueprint(auth_bp)
api.register_blueprint(user_bp)
api.register_blueprint(admin_bp)
api.register_blueprint(academic_session_bp)
api.register_blueprint(major_bp)
api.register_blueprint(classroom_bp)
api.register_blueprint(module_bp)
api.register_blueprint(element_bp)
api.register_blueprint(module_element_bp)
api.register_blueprint(professor_type_bp)
api.register_blueprint(professor_bp)
api.register_blueprint(professor_availability_bp)
api.register_blueprint(student_bp)
api.register_blueprint(teaching_assignment_bp)
api.register_blueprint(scheduling_constraint_bp)
api.register_blueprint(timetable_generation_bp)
api.register_blueprint(event_bp)
api.register_blueprint(event_schedule_bp)
api.register_blueprint(professor_dashboard_bp)
api.register_blueprint(analytics_bp)



