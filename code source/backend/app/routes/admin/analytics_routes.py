"""
Analytics Routes
Provides endpoints for timetable analytics and quality metrics.
"""
from flask import Blueprint, jsonify
from app.services.analytics_service import get_analytics_overview

analytics_bp = Blueprint('analytics', __name__, url_prefix='/analytics')


@analytics_bp.route('/overview', methods=['GET'])
def overview():
    """Get timetable analytics overview."""
    data = get_analytics_overview()
    return jsonify(data), 200
