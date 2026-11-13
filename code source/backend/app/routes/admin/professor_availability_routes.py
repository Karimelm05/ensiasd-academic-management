"""
Professor availability routes
Manages professor schedule and availability
"""
from flask import Blueprint
from app.controllers.admin import professor_availability_controller

professor_availability_bp = Blueprint(
    'availabilities',
    __name__,
    url_prefix='/availabilities'
)


@professor_availability_bp.route(
    '/professors/<int:professor_id>',
    methods=['GET']
)
def get_professor_availabilities(professor_id):
    """Get all availability records for a professor"""
    return professor_availability_controller.get_professor_availabilities(
        professor_id
    )


@professor_availability_bp.route('', methods=['POST'])
def create_availability():
    """Create a new availability record"""
    return professor_availability_controller.create_availability()


@professor_availability_bp.route('/<int:availability_id>', methods=['PUT'])
def update_availability(availability_id):
    """Update availability record"""
    return professor_availability_controller.update_availability(
        availability_id
    )


@professor_availability_bp.route('/<int:availability_id>', methods=['DELETE'])
def delete_availability(availability_id):
    """Delete availability record"""
    return professor_availability_controller.delete_availability(
        availability_id
    )


@professor_availability_bp.route(
    '/professors/<int:professor_id>/weekly-schedule',
    methods=['POST']
)
def set_weekly_schedule(professor_id):
    """Set weekly recurring schedule for a professor"""
    return professor_availability_controller.set_weekly_schedule(professor_id)
