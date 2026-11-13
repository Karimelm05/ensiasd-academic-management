"""
Teaching assignment routes
Manages professor-to-module-element assignments
"""
from flask import Blueprint
from app.controllers.admin import teaching_assignment_controller

teaching_assignment_bp = Blueprint(
    'teaching_assignments',
    __name__,
    url_prefix='/teaching-assignments'
)


@teaching_assignment_bp.route('', methods=['GET'])
def get_teaching_assignments():
    """Get all teaching assignments"""
    return teaching_assignment_controller.get_all_teaching_assignments()


@teaching_assignment_bp.route('', methods=['POST'])
def create_teaching_assignment():
    """Create a new teaching assignment"""
    return teaching_assignment_controller.create_teaching_assignment()


@teaching_assignment_bp.route('/<int:assignment_id>', methods=['GET'])
def get_teaching_assignment(assignment_id):
    """Get teaching assignment by ID"""
    return teaching_assignment_controller.get_teaching_assignment_by_id(
        assignment_id
    )


@teaching_assignment_bp.route('/<int:assignment_id>', methods=['DELETE'])
def delete_teaching_assignment(assignment_id):
    """Delete teaching assignment"""
    return teaching_assignment_controller.delete_teaching_assignment(
        assignment_id
    )


@teaching_assignment_bp.route(
    '/professors/<int:professor_id>',
    methods=['GET']
)
def get_professor_teaching_assignments(professor_id):
    """Get all teaching assignments for a professor"""
    return teaching_assignment_controller.get_professor_assignments(
        professor_id
    )


@teaching_assignment_bp.route(
    '/module-elements/<int:module_element_id>',
    methods=['GET']
)
def get_module_element_teaching_assignments(module_element_id):
    """Get all teaching assignments for a module element"""
    return teaching_assignment_controller.get_module_element_assignments(
        module_element_id
    )


@teaching_assignment_bp.route('/unassigned', methods=['GET'])
def get_unassigned():
    """Get unassigned module elements"""
    return teaching_assignment_controller.get_unassigned_module_elements()


@teaching_assignment_bp.route('/available-professors', methods=['GET'])
def get_available_professors():
    """Get professors available for assignment"""
    return (
        teaching_assignment_controller
        .get_available_professors_for_assignment()
    )


@teaching_assignment_bp.route('/cost-summary', methods=['GET'])
def get_cost_summary():
    """Get teaching cost summary"""
    return teaching_assignment_controller.get_teaching_cost_summary()
