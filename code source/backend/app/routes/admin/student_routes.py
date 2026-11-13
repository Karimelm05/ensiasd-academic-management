"""
Student routes
Manages student information and enrollment
"""
from flask import Blueprint
from app.controllers.admin import student_controller

student_bp = Blueprint('students', __name__, url_prefix='/students')


@student_bp.route('', methods=['GET'])
def get_students():
    """Get all students"""
    return student_controller.get_all_students()


@student_bp.route('', methods=['POST'])
def create_student():
    """Create a new student"""
    return student_controller.create_student()


@student_bp.route('/bulk', methods=['POST'])
def bulk_create_students():
    """Bulk create students"""
    return student_controller.bulk_create_students()


@student_bp.route('/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Get student by ID"""
    return student_controller.get_student_by_id(student_id)


@student_bp.route('/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    """Update student"""
    return student_controller.update_student(student_id)


@student_bp.route('/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete student"""
    return student_controller.delete_student(student_id)


@student_bp.route('/major/<int:major_id>', methods=['GET'])
def get_students_by_major(major_id):
    """Get all students in a major"""
    return student_controller.get_students_by_major(major_id)
