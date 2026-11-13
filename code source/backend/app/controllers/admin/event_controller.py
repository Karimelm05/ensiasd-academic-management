"""
Event Management Controller
Manages events (exams, TPs, conferences, workshops, ceremonies)
"""
from flask import request, jsonify
from app import db
from app.models import (
    Event,
    EventSchedule,
    ModuleElement,
    AcademicSession,
    Classroom,
    Professor,
    Notification,
    Enrollment,
    Student,
)
from datetime import datetime
import json


def get_all_events():
    """Get all events with detailed information"""
    try:
        events = db.session.query(Event).order_by(
            Event.date.desc()
        ).all()
        
        result = []
        for event in events:
            result.append({
                'id': event.id,
                'name': event.name,
                'type': event.type,
                'date': event.date.isoformat() if event.date else None,
                'status': event.status,
                'schedules_count': len(event.schedules) if event.schedules else 0
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_event_by_id(event_id):
    """Get event by ID with full details"""
    try:
        event = db.session.query(Event).get(event_id)
        
        if not event:
            return jsonify({'error': 'Event not found'}), 404
        
        # Get schedules
        schedules_data = []
        for schedule in event.schedules:
            schedules_data.append({
                'id': schedule.id,
                'date': schedule.date.isoformat() if schedule.date else None,
                'start_time': schedule.start_time.strftime('%H:%M') if schedule.start_time else None,
                'end_time': schedule.end_time.strftime('%H:%M') if schedule.end_time else None,
                'room_id': schedule.room_id,
                'room_name': schedule.room.name if schedule.room else None,
                'supervisor_id': schedule.supervisor_id,
                'supervisor_name': schedule.supervisor.user.name if schedule.supervisor else None,
                'capacity_needed': schedule.capacity_needed,
                'registered_count': schedule.registered_count,
                'blocks_regular_schedule': schedule.blocks_regular_schedule
            })
        
        return jsonify({
            'id': event.id,
            'name': event.name,
            'type': event.type,
            'date': event.date.isoformat() if event.date else None,
            'status': event.status,
            'schedules': schedules_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_event():
    """Create a new event"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['name', 'type']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Validate event type
        valid_types = ['exam', 'tp_session', 'conference', 'workshop', 'ceremony']
        if data['type'] not in valid_types:
            return jsonify({'error': f'type must be one of: {", ".join(valid_types)}'}), 400
        
        # Parse date if provided
        event_date = None
        if 'date' in data and data['date']:
            event_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        
        # Create event
        event = Event(
            name=data['name'],
            type=data['type'],
            date=event_date,
            status=data.get('status', 'draft')
        )
        
        db.session.add(event)
        db.session.commit()
        
        return jsonify({
            'message': 'Event created successfully',
            'event_id': event.id,
            'event': {
                'id': event.id,
                'name': event.name,
                'type': event.type,
                'date': event.date.isoformat() if event.date else None,
                'status': event.status
            }
        }), 201
        
    except ValueError as e:
        return jsonify({'error': f'Invalid date format. Use YYYY-MM-DD. {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def update_event(event_id):
    """Update an existing event"""
    try:
        event = db.session.query(Event).get(event_id)
        
        if not event:
            return jsonify({'error': 'Event not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'name' in data:
            event.name = data['name']
        if 'type' in data:
            event.type = data['type']
        if 'date' in data:
            if data['date']:
                event.date = datetime.strptime(data['date'], '%Y-%m-%d').date()
            else:
                event.date = None
        if 'status' in data:
            event.status = data['status']
        
        db.session.commit()
        
        return jsonify({'message': 'Event updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_event(event_id):
    """Delete an event"""
    try:
        event = db.session.query(Event).get(event_id)
        
        if not event:
            return jsonify({'error': 'Event not found'}), 404
        
        db.session.delete(event)
        db.session.commit()
        
        return jsonify({'message': 'Event deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_events_by_type(event_type):
    """Get events by type"""
    try:
        events = db.session.query(Event).filter_by(
            type=event_type
        ).order_by(Event.date.desc()).all()
        
        result = []
        for event in events:
            result.append({
                'id': event.id,
                'name': event.name,
                'type': event.type,
                'date': event.date.isoformat() if event.date else None,
                'status': event.status,
                'schedules_count': len(event.schedules) if event.schedules else 0
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_events_by_academic_session(session_id):
    """Get events by academic session - not supported in current model"""
    try:
        # Since Event model doesn't have academic_session_id field,
        # just return all events
        return get_all_events()
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_upcoming_events():
    """Get upcoming events (today and future)"""
    try:
        from datetime import date
        today = date.today()
        
        events = db.session.query(Event).filter(
            Event.date >= today
        ).order_by(Event.date).limit(20).all()
        
        result = []
        for event in events:
            result.append({
                'id': event.id,
                'name': event.name,
                'type': event.type,
                'date': event.date.isoformat() if event.date else None,
                'status': event.status
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
