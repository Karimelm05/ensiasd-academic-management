"""
Module routes
Manages course modules
"""
from flask import Blueprint
from app.controllers.admin import module_controller

module_bp = Blueprint('modules', __name__, url_prefix='/modules')


@module_bp.route('', methods=['GET'])
def get_modules():
    """Get all modules"""
    return module_controller.get_all_modules()


@module_bp.route('', methods=['POST'])
def create_module():
    """Create a new module"""
    return module_controller.create_module()


@module_bp.route('/<int:module_id>', methods=['GET'])
def get_module(module_id):
    """Get module by ID"""
    return module_controller.get_module_by_id(module_id)


@module_bp.route('/<int:module_id>', methods=['PUT'])
def update_module(module_id):
    """Update module"""
    return module_controller.update_module(module_id)


@module_bp.route('/<int:module_id>', methods=['DELETE'])
def delete_module(module_id):
    """Delete module"""
    return module_controller.delete_module(module_id)


@module_bp.route('/major/<int:major_id>', methods=['GET'])
def get_modules_by_major(major_id):
    """Get modules by major"""
    return module_controller.get_modules_by_major(major_id)


@module_bp.route('/<int:module_id>/elements', methods=['GET'])
def get_module_elements_list(module_id):
    """Get all elements for a module"""
    return module_controller.get_module_elements(module_id)
