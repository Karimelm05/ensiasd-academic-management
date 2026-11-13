"""
Professor Dashboard Routes
Endpoints for the professor's personal dashboard (My Modules, etc.)
"""
from flask import Blueprint
from app.controllers import professor_dashboard_controller

professor_dashboard_bp = Blueprint('professor_dashboard', __name__, url_prefix='/professor-dashboard')

@professor_dashboard_bp.route('/<int:professor_id>/modules', methods=['GET'])
def get_my_modules(professor_id):
    """
    Get modules assigned to the professor.
    Todo: In a real app, professor_id should be derived from the authenticated token.
    """
    return professor_dashboard_controller.get_professor_modules(professor_id)

@professor_dashboard_bp.route('/<int:professor_id>/stats', methods=['GET'])
def get_my_stats(professor_id):
    """
    Get workload statistics for the professor.
    """
    return professor_dashboard_controller.get_professor_stats(professor_id)
