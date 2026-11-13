"""
Event Schedule Routes
Manages event session scheduling
"""
from flask import Blueprint
from app.controllers.admin import event_schedule_controller

event_schedule_bp = Blueprint(
    'event_schedules',
    __name__,
    url_prefix='/event-schedules'
)


@event_schedule_bp.route('', methods=['GET'])
def get_event_schedules():
    """Get all event schedules"""
    return event_schedule_controller.get_all_event_schedules()


@event_schedule_bp.route('/<int:schedule_id>', methods=['GET'])
def get_event_schedule(schedule_id):
    """Get event schedule by ID"""
    return event_schedule_controller.get_event_schedule_by_id(schedule_id)


@event_schedule_bp.route('', methods=['POST'])
def create_event_schedule():
    """Create a new event schedule"""
    return event_schedule_controller.create_event_schedule()


@event_schedule_bp.route('/<int:schedule_id>', methods=['PUT'])
def update_event_schedule(schedule_id):
    """Update an event schedule"""
    return event_schedule_controller.update_event_schedule(schedule_id)


@event_schedule_bp.route('/<int:schedule_id>', methods=['DELETE'])
def delete_event_schedule(schedule_id):
    """Delete an event schedule"""
    return event_schedule_controller.delete_event_schedule(schedule_id)


@event_schedule_bp.route('/event/<int:event_id>', methods=['GET'])
def get_schedules_by_event(event_id):
    """Get all schedules for an event"""
    return event_schedule_controller.get_schedules_by_event(event_id)


@event_schedule_bp.route('/check-conflicts', methods=['POST'])
def check_conflicts():
    """Check for scheduling conflicts"""
    return event_schedule_controller.check_schedule_conflicts()
