"""
Scheduling Constraint Routes
Manages constraints for timetable generation
"""
from flask import Blueprint
from app.controllers.admin import scheduling_constraint_controller

scheduling_constraint_bp = Blueprint(
    'scheduling_constraints',
    __name__,
    url_prefix='/scheduling-constraints'
)


@scheduling_constraint_bp.route('', methods=['GET'])
def get_constraints():
    """Get all scheduling constraints"""
    return scheduling_constraint_controller.get_all_constraints()


@scheduling_constraint_bp.route('/<int:constraint_id>', methods=['GET'])
def get_constraint(constraint_id):
    """Get constraint by ID"""
    return scheduling_constraint_controller.get_constraint_by_id(constraint_id)


@scheduling_constraint_bp.route('', methods=['POST'])
def create_constraint():
    """Create a new scheduling constraint"""
    return scheduling_constraint_controller.create_constraint()


@scheduling_constraint_bp.route('/<int:constraint_id>', methods=['PUT'])
def update_constraint(constraint_id):
    """Update an existing constraint"""
    return scheduling_constraint_controller.update_constraint(constraint_id)


@scheduling_constraint_bp.route('/<int:constraint_id>', methods=['DELETE'])
def delete_constraint(constraint_id):
    """Delete a constraint"""
    return scheduling_constraint_controller.delete_constraint(constraint_id)


@scheduling_constraint_bp.route('/global', methods=['GET'])
def get_global_constraint():
    """Get the active global constraint"""
    return scheduling_constraint_controller.get_global_constraint()


@scheduling_constraint_bp.route('/global/default', methods=['POST'])
def create_default_global():
    """Create default global constraint"""
    return scheduling_constraint_controller.create_default_global_constraint()
