"""
Element routes
Manages course elements (sub-components of modules)
"""
from flask import Blueprint
from app.controllers.admin import element_controller

element_bp = Blueprint('elements', __name__, url_prefix='/elements')


@element_bp.route('', methods=['GET'])
def get_elements():
    """Get all elements"""
    return element_controller.get_all_elements()


@element_bp.route('', methods=['POST'])
def create_element():
    """Create a new element"""
    return element_controller.create_element()


@element_bp.route('/<int:element_id>', methods=['GET'])
def get_element(element_id):
    """Get element by ID"""
    return element_controller.get_element_by_id(element_id)


@element_bp.route('/<int:element_id>', methods=['PUT'])
def update_element(element_id):
    """Update element"""
    return element_controller.update_element(element_id)


@element_bp.route('/<int:element_id>', methods=['DELETE'])
def delete_element(element_id):
    """Delete element"""
    return element_controller.delete_element(element_id)


@element_bp.route('/<int:element_id>/usage', methods=['GET'])
def get_element_usage(element_id):
    """Get element usage information"""
    return element_controller.get_element_usage(element_id)


@element_bp.route('/search/<query>', methods=['GET'])
def search_elements(query):
    """Search elements"""
    return element_controller.search_elements(query)
