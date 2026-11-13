"""
User routes
Handles general user-related endpoints
"""
from flask import Blueprint
from app.controllers import user_controller

user_bp = Blueprint('users', __name__, url_prefix='/users')


@user_bp.route('', methods=['GET'])
def get_users():
    """Get all users"""
    return user_controller.get_all_users()


@user_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get user by ID"""
    return user_controller.get_user_by_id(user_id)
