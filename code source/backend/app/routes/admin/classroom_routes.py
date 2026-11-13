"""
Classroom routes
Manages physical classroom resources
"""
from flask import Blueprint
from app.controllers.admin import classroom_controller

classroom_bp = Blueprint('classrooms', __name__, url_prefix='/classrooms')


@classroom_bp.route('', methods=['GET'])
def get_classrooms():
    """Get all classrooms"""
    return classroom_controller.get_all_classrooms()


@classroom_bp.route('', methods=['POST'])
def create_classroom():
    """Create a new classroom"""
    return classroom_controller.create_classroom()


@classroom_bp.route('/<int:classroom_id>', methods=['GET'])
def get_classroom(classroom_id):
    """Get classroom by ID"""
    return classroom_controller.get_classroom_by_id(classroom_id)


@classroom_bp.route('/<int:classroom_id>', methods=['PUT'])
def update_classroom(classroom_id):
    """Update classroom"""
    return classroom_controller.update_classroom(classroom_id)


@classroom_bp.route('/<int:classroom_id>', methods=['DELETE'])
def delete_classroom(classroom_id):
    """Delete classroom"""
    return classroom_controller.delete_classroom(classroom_id)


@classroom_bp.route('/building/<building>', methods=['GET'])
def get_classrooms_by_building(building):
    """Get classrooms by building"""
    return classroom_controller.get_classrooms_by_building(building)


@classroom_bp.route('/capacity/<int:min_capacity>', methods=['GET'])
def get_classrooms_by_capacity(min_capacity):
    """Get classrooms with minimum capacity"""
    return classroom_controller.get_classrooms_by_capacity(min_capacity)


@classroom_bp.route('/available', methods=['GET'])
def get_available_classrooms():
    """Get available classrooms"""
    return classroom_controller.get_available_classrooms()
