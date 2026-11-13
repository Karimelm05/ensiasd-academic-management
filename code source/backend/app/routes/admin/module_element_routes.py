"""
Module-Element association routes
Manages the relationship between modules and their elements
"""
from flask import Blueprint
from app.controllers.admin import module_element_controller

module_element_bp = Blueprint(
    'module_elements',
    __name__,
    url_prefix='/module-elements'
)


@module_element_bp.route('', methods=['GET'])
def get_module_elements():
    """Get all module-element associations"""
    return module_element_controller.get_all_module_elements()


@module_element_bp.route('', methods=['POST'])
def create_module_element():
    """Create a new module-element association"""
    return module_element_controller.create_module_element()


@module_element_bp.route('/<int:module_element_id>', methods=['GET'])
def get_module_element(module_element_id):
    """Get module-element by ID"""
    return module_element_controller.get_module_element_by_id(
        module_element_id
    )


@module_element_bp.route('/<int:module_element_id>', methods=['PUT'])
def update_module_element(module_element_id):
    """Update module-element association"""
    return module_element_controller.update_module_element(module_element_id)


@module_element_bp.route('/<int:module_element_id>', methods=['DELETE'])
def delete_module_element(module_element_id):
    """Delete module-element association"""
    return module_element_controller.delete_module_element(module_element_id)


@module_element_bp.route('/module/<int:module_id>', methods=['GET'])
def get_module_elements_by_module(module_id):
    """Get all elements for a module"""
    return module_element_controller.get_module_elements_by_module(module_id)


@module_element_bp.route('/element/<int:element_id>', methods=['GET'])
def get_module_elements_by_element(element_id):
    """Get all modules using an element"""
    return module_element_controller.get_module_elements_by_element(element_id)
