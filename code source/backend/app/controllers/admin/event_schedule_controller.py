"""
Event Schedule Controller
Manages event session scheduling with capacity and conflict validation
"""
from flask import request, jsonify
from app import db
from app.models import (
    Event,
    EventSchedule,
    Classroom,
    Professor,
    Schedule,
    Notification,
    Enrollment,
    Student,
    ProfessorModuleElement,
)
from datetime import datetime, time
from sqlalchemy import and_, or_


def get_all_event_schedules():
    """Get all event schedules"""
    try:
        schedules = db.session.query(EventSchedule).order_by(
            EventSchedule.date.desc(),
            EventSchedule.start_time
        ).all()
        
        result = []
        for schedule in schedules:
            result.append({
                'id': schedule.id,
                'event_id': schedule.event_id,
                'event_name': schedule.event.name if schedule.event else None,
                'event_type': schedule.event.event_type if schedule.event else None,
                'date': schedule.date.isoformat() if schedule.date else None,
                'start_time': schedule.start_time.strftime('%H:%M') if schedule.start_time else None,
                'end_time': schedule.end_time.strftime('%H:%M') if schedule.end_time else None,
                'room_id': schedule.room_id,
                'room_name': schedule.room.name if schedule.room else None,
                'supervisor_id': schedule.supervisor_id,
                'supervisor_name': schedule.supervisor.user.name if schedule.supervisor else None,
                'capacity_needed': schedule.capacity_needed,
                'registered_count': schedule.registered_count,
                'status': schedule.status
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_event_schedule_by_id(schedule_id):
    """Get event schedule by ID"""
    try:
        schedule = db.session.query(EventSchedule).get(schedule_id)
        
        if not schedule:
            return jsonify({'error': 'Event schedule not found'}), 404
        
        return jsonify({
            'id': schedule.id,
            'event_id': schedule.event_id,
            'event_name': schedule.event.name if schedule.event else None,
            'date': schedule.date.isoformat() if schedule.date else None,
            'start_time': schedule.start_time.strftime('%H:%M') if schedule.start_time else None,
            'end_time': schedule.end_time.strftime('%H:%M') if schedule.end_time else None,
            'room_id': schedule.room_id,
            'room_name': schedule.room.name if schedule.room else None,
            'room_capacity': schedule.room.capacity if schedule.room else None,
            'supervisor_id': schedule.supervisor_id,
            'supervisor_name': schedule.supervisor.user.name if schedule.supervisor else None,
            'capacity_needed': schedule.capacity_needed,
            'registered_count': schedule.registered_count,
            'status': schedule.status,
            'notes': schedule.notes,
            'blocks_regular_schedule': schedule.blocks_regular_schedule
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_event_schedule():
    """Create a new event schedule with validation"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['event_id', 'date', 'start_time', 'end_time']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Verify event exists
        event = db.session.query(Event).get(data['event_id'])
        if not event:
            return jsonify({'error': 'Event not found'}), 404
        
        # Parse date and times
        schedule_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        
        # Validate time range
        if end_time <= start_time:
            return jsonify({'error': 'end_time must be after start_time'}), 400
        
        # Validate classroom if provided
        classroom = None
        if 'room_id' in data and data['room_id']:
            classroom = db.session.query(Classroom).get(data['room_id'])
            if not classroom:
                return jsonify({'error': 'Classroom not found'}), 404
            
            # Validate capacity
            capacity_needed = data.get('capacity_needed', 0)
            if classroom.capacity and capacity_needed > classroom.capacity:
                return jsonify({
                    'error': f'Classroom capacity ({classroom.capacity}) is less than needed ({capacity_needed})'
                }), 400
            
            # Check for classroom conflicts
            conflict = check_classroom_conflict(
                data['room_id'],
                schedule_date,
                start_time,
                end_time
            )
            if conflict:
                return jsonify({
                    'error': 'Classroom conflict detected',
                    'conflict': conflict
                }), 409
        
        # Validate professor if provided
        if 'supervisor_id' in data and data['supervisor_id']:
            professor = db.session.query(Professor).get(data['supervisor_id'])
            if not professor:
                return jsonify({'error': 'Professor not found'}), 404
            
            # Check professor availability
            conflict = check_professor_conflict(
                data['supervisor_id'],
                schedule_date,
                start_time,
                end_time
            )
            if conflict:
                return jsonify({
                    'warning': 'Professor has a potential conflict',
                    'conflict': conflict
                }), 200  # Warning, not error
        
        # Create time string
        time_str = f"{start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}"
        
        # Create event schedule
        event_schedule = EventSchedule(
            event_id=data['event_id'],
            date=schedule_date,
            start_time=start_time,
            end_time=end_time,
            time=time_str,
            room_id=data.get('room_id'),
            supervisor_id=data.get('supervisor_id'),
            capacity_needed=data.get('capacity_needed'),
            status=data.get('status', 'scheduled'),
            notes=data.get('notes'),
            blocks_regular_schedule=data.get('blocks_regular_schedule', False)
        )
        
        db.session.add(event_schedule)
        db.session.commit()
        
        # Send notifications
        notifications_sent = send_event_schedule_notifications(event_schedule)
        
        return jsonify({
            'message': 'Event schedule created successfully',
            'schedule_id': event_schedule.id,
            'notifications_sent': notifications_sent,
            'schedule': {
                'id': event_schedule.id,
                'event_name': event.name,
                'date': schedule_date.isoformat(),
                'time': time_str,
                'room_name': classroom.name if classroom else None
            }
        }), 201
        
    except ValueError as e:
        return jsonify({'error': f'Invalid format. {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def check_classroom_conflict(room_id, date, start_time, end_time, exclude_schedule_id=None):
    """Check for classroom conflicts"""
    try:
        # Check regular schedules
        regular_conflicts = db.session.query(Schedule).filter(
            Schedule.room_id == room_id,
            Schedule.date == date,
            Schedule.status != 'cancelled'
        ).all()
        
        for schedule in regular_conflicts:
            if schedule.start_time and schedule.end_time:
                # Check time overlap
                if (start_time < schedule.end_time and end_time > schedule.start_time):
                    return {
                        'type': 'regular_schedule',
                        'schedule_id': schedule.id,
                        'time': f"{schedule.start_time.strftime('%H:%M')} - {schedule.end_time.strftime('%H:%M')}"
                    }
        
        # Check event schedules
        event_conflicts = db.session.query(EventSchedule).filter(
            EventSchedule.room_id == room_id,
            EventSchedule.date == date,
            EventSchedule.status != 'cancelled'
        )
        
        if exclude_schedule_id:
            event_conflicts = event_conflicts.filter(
                EventSchedule.id != exclude_schedule_id
            )
        
        event_conflicts = event_conflicts.all()
        
        for schedule in event_conflicts:
            if (start_time < schedule.end_time and end_time > schedule.start_time):
                return {
                    'type': 'event_schedule',
                    'schedule_id': schedule.id,
                    'event_name': schedule.event.name if schedule.event else 'Unknown',
                    'time': f"{schedule.start_time.strftime('%H:%M')} - {schedule.end_time.strftime('%H:%M')}"
                }
        
        return None
        
    except Exception as e:
        print(f"Error checking classroom conflict: {str(e)}")
        return None


def check_professor_conflict(professor_id, date, start_time, end_time, exclude_schedule_id=None):
    """Check for professor conflicts"""
    try:
        # Check regular teaching schedules
        regular_conflicts = db.session.query(Schedule).join(
            ProfessorModuleElement,
            Schedule.professor_module_element_id == ProfessorModuleElement.id
        ).filter(
            ProfessorModuleElement.professor_id == professor_id,
            Schedule.date == date,
            Schedule.status != 'cancelled'
        ).all()
        
        for schedule in regular_conflicts:
            if schedule.start_time and schedule.end_time:
                if (start_time < schedule.end_time and end_time > schedule.start_time):
                    return {
                        'type': 'regular_schedule',
                        'schedule_id': schedule.id,
                        'time': f"{schedule.start_time.strftime('%H:%M')} - {schedule.end_time.strftime('%H:%M')}"
                    }
        
        # Check event schedules
        event_conflicts = db.session.query(EventSchedule).filter(
            EventSchedule.supervisor_id == professor_id,
            EventSchedule.date == date,
            EventSchedule.status != 'cancelled'
        )
        
        if exclude_schedule_id:
            event_conflicts = event_conflicts.filter(
                EventSchedule.id != exclude_schedule_id
            )
        
        event_conflicts = event_conflicts.all()
        
        for schedule in event_conflicts:
            if (start_time < schedule.end_time and end_time > schedule.start_time):
                return {
                    'type': 'event_schedule',
                    'schedule_id': schedule.id,
                    'event_name': schedule.event.name if schedule.event else 'Unknown',
                    'time': f"{schedule.start_time.strftime('%H:%M')} - {schedule.end_time.strftime('%H:%M')}"
                }
        
        return None
        
    except Exception as e:
        print(f"Error checking professor conflict: {str(e)}")
        return None


def send_event_schedule_notifications(event_schedule):
    """Send notifications for event schedule"""
    try:
        notifications_sent = 0
        event = event_schedule.event
        
        # Notification title and message
        title = f"New Event: {event.name}"
        message = f"{event.event_type.replace('_', ' ').title()} scheduled for {event_schedule.date.strftime('%B %d, %Y')} at {event_schedule.start_time.strftime('%H:%M')}"
        
        if event_schedule.room:
            message += f" in {event_schedule.room.name}"
        
        # Notify supervisor
        if event_schedule.supervisor:
            notification = Notification(
                user_id=event_schedule.supervisor.user_id,
                title=title,
                message=f"You are assigned to supervise: {message}",
                type='event_assignment'
            )
            db.session.add(notification)
            notifications_sent += 1
        
        # Notify students if event is linked to module
        if event.module_element_id and event.participant_type in ['students', 'mixed']:
            # Get enrolled students
            enrollments = db.session.query(Enrollment).filter_by(
                module_element_id=event.module_element_id,
                academic_session_id=event.academic_session_id
            ).all()
            
            for enrollment in enrollments:
                notification = Notification(
                    user_id=enrollment.student.user_id,
                    title=title,
                    message=message,
                    type='event_notification'
                )
                db.session.add(notification)
                notifications_sent += 1
        
        db.session.commit()
        return notifications_sent
        
    except Exception as e:
        print(f"Error sending notifications: {str(e)}")
        return 0


def update_event_schedule(schedule_id):
    """Update an event schedule"""
    try:
        schedule = db.session.query(EventSchedule).get(schedule_id)
        
        if not schedule:
            return jsonify({'error': 'Event schedule not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'date' in data:
            schedule.date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        if 'start_time' in data:
            schedule.start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        if 'end_time' in data:
            schedule.end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        
        # Update time string if times changed
        if 'start_time' in data or 'end_time' in data:
            schedule.time = f"{schedule.start_time.strftime('%H:%M')} - {schedule.end_time.strftime('%H:%M')}"
        
        if 'room_id' in data:
            schedule.room_id = data['room_id']
        if 'supervisor_id' in data:
            schedule.supervisor_id = data['supervisor_id']
        if 'capacity_needed' in data:
            schedule.capacity_needed = data['capacity_needed']
        if 'status' in data:
            schedule.status = data['status']
        if 'notes' in data:
            schedule.notes = data['notes']
        if 'blocks_regular_schedule' in data:
            schedule.blocks_regular_schedule = data['blocks_regular_schedule']
        
        db.session.commit()
        
        return jsonify({'message': 'Event schedule updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_event_schedule(schedule_id):
    """Delete an event schedule"""
    try:
        schedule = db.session.query(EventSchedule).get(schedule_id)
        
        if not schedule:
            return jsonify({'error': 'Event schedule not found'}), 404
        
        db.session.delete(schedule)
        db.session.commit()
        
        return jsonify({'message': 'Event schedule deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_schedules_by_event(event_id):
    """Get all schedules for a specific event"""
    try:
        schedules = db.session.query(EventSchedule).filter_by(
            event_id=event_id
        ).order_by(EventSchedule.date, EventSchedule.start_time).all()
        
        result = []
        for schedule in schedules:
            result.append({
                'id': schedule.id,
                'date': schedule.date.isoformat() if schedule.date else None,
                'start_time': schedule.start_time.strftime('%H:%M') if schedule.start_time else None,
                'end_time': schedule.end_time.strftime('%H:%M') if schedule.end_time else None,
                'room_name': schedule.room.name if schedule.room else None,
                'supervisor_name': schedule.supervisor.user.name if schedule.supervisor else None,
                'status': schedule.status
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def check_schedule_conflicts():
    """Check for conflicts in event scheduling"""
    try:
        data = request.get_json()
        
        required_fields = ['room_id', 'date', 'start_time', 'end_time']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        schedule_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        
        classroom_conflict = check_classroom_conflict(
            data['room_id'],
            schedule_date,
            start_time,
            end_time,
            data.get('exclude_schedule_id')
        )
        
        professor_conflict = None
        if 'supervisor_id' in data and data['supervisor_id']:
            professor_conflict = check_professor_conflict(
                data['supervisor_id'],
                schedule_date,
                start_time,
                end_time,
                data.get('exclude_schedule_id')
            )
        
        return jsonify({
            'has_conflicts': bool(classroom_conflict or professor_conflict),
            'classroom_conflict': classroom_conflict,
            'professor_conflict': professor_conflict
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
