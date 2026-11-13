"""
Professor type routes
Manages professor categories (permanent, vacataire, etc.)
"""
from flask import Blueprint
from app.controllers.admin import professor_type_controller

professor_type_bp = Blueprint(
    'professor_types',
    __name__,
    url_prefix='/professor-types'
)


@professor_type_bp.route('', methods=['GET'])
def get_professor_types():
    """Get all professor types"""
    return professor_type_controller.get_all_professor_types()


@professor_type_bp.route('', methods=['POST'])
def create_professor_type():
    """Create a new professor type"""
    return professor_type_controller.create_professor_type()


@professor_type_bp.route('/<int:professor_type_id>', methods=['GET'])
def get_professor_type(professor_type_id):
    """Get professor type by ID"""
    return professor_type_controller.get_professor_type_by_id(
        professor_type_id
    )


@professor_type_bp.route('/<int:professor_type_id>', methods=['PUT'])
def update_professor_type(professor_type_id):
    """Update professor type"""
    return professor_type_controller.update_professor_type(professor_type_id)


@professor_type_bp.route('/<int:professor_type_id>', methods=['DELETE'])
def delete_professor_type(professor_type_id):
    """Delete professor type"""
    return professor_type_controller.delete_professor_type(professor_type_id)
