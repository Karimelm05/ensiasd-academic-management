"""
Professor routes
Manages professor information and workload
"""
from flask import Blueprint
from app.controllers.admin import professor_controller

professor_bp = Blueprint('professors', __name__, url_prefix='/professors')


@professor_bp.route('', methods=['GET'])
def get_professors():
    """Get all professors"""
    return professor_controller.get_all_professors()


@professor_bp.route('', methods=['POST'])
def create_professor():
    """Create a new professor"""
    return professor_controller.create_professor()


@professor_bp.route('/<int:professor_id>', methods=['GET'])
def get_professor(professor_id):
    """Get professor by ID"""
    return professor_controller.get_professor_by_id(professor_id)


@professor_bp.route('/<int:professor_id>', methods=['PUT'])
def update_professor(professor_id):
    """Update professor"""
    return professor_controller.update_professor(professor_id)


@professor_bp.route('/<int:professor_id>', methods=['DELETE'])
def delete_professor(professor_id):
    """Delete professor"""
    return professor_controller.delete_professor(professor_id)


@professor_bp.route('/<int:professor_id>/workload', methods=['GET'])
def get_professor_workload(professor_id):
    """Get professor workload summary"""
    return professor_controller.get_professor_workload(professor_id)


@professor_bp.route('/workload-summary', methods=['GET'])
def get_workload_summary():
    """Get workload summary for all professors"""
    return professor_controller.get_workload_summary()
