"""
Authentication routes
"""
from flask import Blueprint
from app.controllers import auth_controller

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['POST'])
def login():
    """Unified login endpoint"""
    return auth_controller.login()

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout endpoint"""
    return auth_controller.logout()
