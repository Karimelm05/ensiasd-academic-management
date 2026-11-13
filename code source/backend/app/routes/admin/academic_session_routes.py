"""
Academic session routes
Manages academic years and semesters
"""
from flask import Blueprint
from app.controllers.admin import academic_session_controller

academic_session_bp = Blueprint(
    'academic_sessions',
    __name__,
    url_prefix='/academic-sessions'
)


@academic_session_bp.route('', methods=['GET'])
def get_academic_sessions():
    """Get all academic sessions"""
    return academic_session_controller.get_all_academic_sessions()


@academic_session_bp.route('', methods=['POST'])
def create_academic_session():
    """Create a new academic session"""
    return academic_session_controller.create_academic_session()


@academic_session_bp.route('/<int:session_id>', methods=['GET'])
def get_academic_session(session_id):
    """Get academic session by ID"""
    return academic_session_controller.get_academic_session_by_id(session_id)


@academic_session_bp.route('/<int:session_id>', methods=['PUT'])
def update_academic_session(session_id):
    """Update academic session"""
    return academic_session_controller.update_academic_session(session_id)


@academic_session_bp.route('/<int:session_id>', methods=['DELETE'])
def delete_academic_session(session_id):
    """Delete academic session"""
    return academic_session_controller.delete_academic_session(session_id)


@academic_session_bp.route('/active', methods=['GET'])
def get_active_session():
    """Get the active academic session"""
    return academic_session_controller.get_active_academic_session()
