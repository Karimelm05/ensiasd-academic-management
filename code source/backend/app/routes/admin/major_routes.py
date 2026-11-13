"""
Major (specialization/program) routes
"""
from flask import Blueprint
from app.controllers.admin import major_controller

major_bp = Blueprint('majors', __name__, url_prefix='/majors')


@major_bp.route('', methods=['GET'])
def get_majors():
    """Get all majors"""
    return major_controller.get_all_majors()


@major_bp.route('', methods=['POST'])
def create_major():
    """Create a new major"""
    return major_controller.create_major()


@major_bp.route('/<int:major_id>', methods=['GET'])
def get_major(major_id):
    """Get major by ID"""
    return major_controller.get_major_by_id(major_id)


@major_bp.route('/<int:major_id>', methods=['PUT'])
def update_major(major_id):
    """Update major"""
    return major_controller.update_major(major_id)


@major_bp.route('/<int:major_id>', methods=['DELETE'])
def delete_major(major_id):
    """Delete major"""
    return major_controller.delete_major(major_id)


@major_bp.route('/academic-year/<academic_year>', methods=['GET'])
def get_majors_by_year(academic_year):
    """Get majors by academic year"""
    return major_controller.get_majors_by_academic_year(academic_year)


@major_bp.route('/<int:major_id>/modules', methods=['GET'])
def get_major_modules(major_id):
    """Get all modules for a major"""
    return major_controller.get_major_modules(major_id)
