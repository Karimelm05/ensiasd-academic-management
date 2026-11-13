"""
Admin authentication and management routes
"""
from flask import Blueprint
from app.controllers.admin import admin_controller

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/login', methods=['POST'])
def admin_login():
    """Admin login endpoint"""
    return admin_controller.admin_login()


@admin_bp.route('/dashboard', methods=['GET'])
def admin_dashboard():
    """Get admin dashboard data"""
    return admin_controller.get_admin_dashboard()


@admin_bp.route('/<int:admin_id>', methods=['GET'])
def get_admin(admin_id):
    """Get admin by ID"""
    return admin_controller.get_admin_by_id(admin_id)


@admin_bp.route('/logs', methods=['GET'])
def get_logs():
    """Get system logs"""
    return admin_controller.get_logs()
