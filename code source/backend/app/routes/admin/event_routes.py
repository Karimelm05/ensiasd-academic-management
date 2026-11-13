"""
Event Routes
Manages events (exams, TPs, conferences, workshops, ceremonies)
"""
from flask import Blueprint
from app.controllers.admin import event_controller

event_bp = Blueprint(
    'events',
    __name__,
    url_prefix='/events'
)


@event_bp.route('', methods=['GET'])
def get_events():
    """Get all events"""
    return event_controller.get_all_events()


@event_bp.route('/<int:event_id>', methods=['GET'])
def get_event(event_id):
    """Get event by ID"""
    return event_controller.get_event_by_id(event_id)


@event_bp.route('', methods=['POST'])
def create_event():
    """Create a new event"""
    return event_controller.create_event()


@event_bp.route('/<int:event_id>', methods=['PUT'])
def update_event(event_id):
    """Update an event"""
    return event_controller.update_event(event_id)


@event_bp.route('/<int:event_id>', methods=['DELETE'])
def delete_event(event_id):
    """Delete an event"""
    return event_controller.delete_event(event_id)


@event_bp.route('/type/<string:event_type>', methods=['GET'])
def get_events_by_type(event_type):
    """Get events by type"""
    return event_controller.get_events_by_type(event_type)


@event_bp.route('/session/<int:session_id>', methods=['GET'])
def get_events_by_session(session_id):
    """Get events by academic session"""
    return event_controller.get_events_by_academic_session(session_id)


@event_bp.route('/upcoming', methods=['GET'])
def get_upcoming_events():
    """Get upcoming events"""
    return event_controller.get_upcoming_events()
