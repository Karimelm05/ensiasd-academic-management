from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from app import db
from app.models import ProfessorAvailability, Professor
from datetime import datetime


def get_professor_availabilities(professor_id):
    """
    Get all availabilities for a specific professor
    """
    try:
        professor = Professor.query.get(professor_id)
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404
        
        availabilities = ProfessorAvailability.query.filter_by(
            professor_id=professor_id
        ).all()
        
        # Separate recurring and specific date availabilities
        recurring = []
        specific_dates = []
        
        for avail in availabilities:
            start_time_str = (
                avail.start_time.strftime('%H:%M')
                if avail.start_time else None
            )
            end_time_str = (
                avail.end_time.strftime('%H:%M')
                if avail.end_time else None
            )
            created_at_str = (
                avail.created_at.isoformat()
                if avail.created_at else None
            )
            avail_data = {
                'id': avail.id,
                'is_available': avail.is_available,
                'start_time': start_time_str,
                'end_time': end_time_str,
                'reason': avail.reason,
                'created_at': created_at_str
            }
            
            if avail.day_of_week:
                avail_data['day_of_week'] = avail.day_of_week
                recurring.append(avail_data)
            elif avail.specific_date:
                avail_data['specific_date'] = avail.specific_date.isoformat()
                specific_dates.append(avail_data)
        
        return jsonify({
            'professor_id': professor_id,
            'professor_name': professor.user.name if professor.user else None,
            'recurring_weekly': recurring,
            'specific_dates': specific_dates
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_availability():
    """
    Create availability for a professor
    Supports both recurring weekly schedule and specific dates
    
    For recurring weekly availability:
    {
        "professor_id": 1,
        "day_of_week": "Monday",
        "start_time": "08:00",
        "end_time": "16:00",
        "is_available": true
    }
    
    For specific date availability:
    {
        "professor_id": 1,
        "specific_date": "2025-12-15",
        "start_time": "08:00",
        "end_time": "12:00",
        "is_available": false,
        "reason": "Conference"
    }
    
    For date range (creates multiple entries):
    {
        "professor_id": 1,
        "start_date": "2025-12-20",
        "end_date": "2025-12-22",
        "is_available": false,
        "reason": "Vacation"
    }
    """
    try:
        data = parse_request_json()
        
        # If professor_id missing or invalid, use first professor
        professor_id = data.get('professor_id')
        if not professor_id:
            first_prof = Professor.query.first()
            if first_prof:
                data['professor_id'] = first_prof.id
                professor_id = first_prof.id
            else:
                return jsonify({'error': 'No professor exists; create one first'}), 400
        
        # Verify professor exists
        professor = Professor.query.get(professor_id)
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404
        
        # Check if it's a date range
        if data.get('start_date') and data.get('end_date'):
            return create_availability_date_range(data)
        
        # Validate that either day_of_week or specific_date is provided
        if not data.get('day_of_week') and not data.get('specific_date'):
            return jsonify({
                'error': 'Either day_of_week or specific_date must be provided'
            }), 400
        
        # Parse time strings
        start_time = None
        end_time = None
        specific_date = None
        
        if data.get('start_time'):
            start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        if data.get('end_time'):
            end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        if data.get('specific_date'):
            specific_date = datetime.strptime(
                data['specific_date'], '%Y-%m-%d').date()
        
        # Create availability record
        availability = ProfessorAvailability(
            professor_id=data['professor_id'],
            day_of_week=data.get('day_of_week'),
            specific_date=specific_date,
            start_time=start_time,
            end_time=end_time,
            is_available=data.get('is_available', True),
            reason=data.get('reason')
        )
        
        db.session.add(availability)
        db.session.commit()
        
        specific_date_str = (
            availability.specific_date.isoformat()
            if availability.specific_date else None
        )
        start_time_str = (
            availability.start_time.strftime('%H:%M')
            if availability.start_time else None
        )
        end_time_str = (
            availability.end_time.strftime('%H:%M')
            if availability.end_time else None
        )
        
        return jsonify({
            'message': 'Availability created successfully',
            'availability': {
                'id': availability.id,
                'professor_id': availability.professor_id,
                'day_of_week': availability.day_of_week,
                'specific_date': specific_date_str,
                'start_time': start_time_str,
                'end_time': end_time_str,
                'is_available': availability.is_available,
                'reason': availability.reason
            }
        }), 201
        
    except ValueError as ve:
        return jsonify({'error': f'Invalid time format: {str(ve)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def create_availability_date_range(data):
    """
    Create availability entries for a date range
    """
    try:
        from datetime import datetime, timedelta
        
        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
        
        if start_date > end_date:
            return jsonify(
                {
                    'error': 'start_date must be before or equal to end_date'
                    }), 400
        
        # Parse time strings if provided
        start_time = None
        end_time = None
        
        if data.get('start_time'):
            start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        if data.get('end_time'):
            end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        
        # Create availability for each date in range
        created_count = 0
        current_date = start_date
        
        while current_date <= end_date:
            availability = ProfessorAvailability(
                professor_id=data['professor_id'],
                specific_date=current_date,
                start_time=start_time,
                end_time=end_time,
                is_available=data.get('is_available', True),
                reason=data.get('reason')
            )
            db.session.add(availability)
            created_count += 1
            current_date += timedelta(days=1)
        
        db.session.commit()
        
        return jsonify({
            'message': f'Created {created_count} availability entries',
            'date_range': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'is_available': data.get('is_available', True),
                'reason': data.get('reason')
            }
        }), 201
        
    except ValueError as ve:
        return jsonify({'error': f'Invalid date/time format: {str(ve)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def update_availability(availability_id):
    """
    Update an availability record
    """
    try:
        availability = ProfessorAvailability.query.get(availability_id)
        
        if not availability:
            return jsonify({'error': 'Availability not found'}), 404
        
            data = parse_request_json()
        
        # Update fields
        if 'start_time' in data:
            availability.start_time = datetime.strptime(
                data['start_time'], '%H:%M').time()
        if 'end_time' in data:
            availability.end_time = datetime.strptime(
                data['end_time'], '%H:%M').time()
        if 'is_available' in data:
            availability.is_available = data['is_available']
        if 'reason' in data:
            availability.reason = data['reason']
        if 'day_of_week' in data:
            availability.day_of_week = data['day_of_week']
        if 'specific_date' in data:
            if data.get('specific_date'):
                availability.specific_date = datetime.strptime(
                    data['specific_date'], '%Y-%m-%d').date()
            else:
                availability.specific_date = None
        
        db.session.commit()
        
        specific_date_str = (
            availability.specific_date.isoformat()
            if availability.specific_date else None
        )
        start_time_str = (
            availability.start_time.strftime('%H:%M')
            if availability.start_time else None
        )
        end_time_str = (
            availability.end_time.strftime('%H:%M')
            if availability.end_time else None
        )

        return jsonify({
            'message': 'Availability updated successfully',
            'availability': {
                'id': availability.id,
                'day_of_week': availability.day_of_week,
                'specific_date': specific_date_str,
                'start_time': start_time_str,
                'end_time': end_time_str,
                'is_available': availability.is_available,
                'reason': availability.reason
            }
        }), 200
        
    except ValueError as ve:
        return jsonify({'error': f'Invalid time format: {str(ve)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_availability(availability_id):
    """
    Delete an availability record
    """
    try:
        availability = ProfessorAvailability.query.get(availability_id)
        
        if not availability:
            return jsonify({'error': 'Availability not found'}), 404
        
        db.session.delete(availability)
        db.session.commit()
        
        return jsonify({'message': 'Availability deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def set_weekly_schedule(professor_id):
    """
    Set entire weekly schedule for a professor at once
    {
        "professor_id": 1,
        "schedule": {
            "Monday": {
            "start_time": "08:00", "end_time": "16:00", "is_available": true},
            "Tuesday": {
            "start_time": "08:00", "end_time": "12:00", "is_available": true},
            "Wednesday": {"is_available": false},
            "Thursday": {
            "start_time": "14:00", "end_time": "18:00", "is_available": true},
            "Friday": {
            "start_time": "08:00", "end_time": "16:00", "is_available": true}
        }
    }
    """
    try:
        professor = Professor.query.get(professor_id)
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404
        
        data = parse_request_json()
        schedule = data.get('schedule', {})
        
        # Delete existing recurring availabilities
        ProfessorAvailability.query.filter_by(
            professor_id=professor_id
        ).filter(
            ProfessorAvailability.day_of_week.isnot(None)
        ).delete(synchronize_session=False)
        
        # Create new weekly schedule
        created_count = 0
        for day, settings in schedule.items():
            start_time = None
            end_time = None
            
            if settings.get('start_time'):
                start_time = datetime.strptime(
                    settings['start_time'], '%H:%M').time()
            if settings.get('end_time'):
                end_time = datetime.strptime(
                    settings['end_time'], '%H:%M').time()
            
            availability = ProfessorAvailability(
                professor_id=professor_id,
                day_of_week=day,
                start_time=start_time,
                end_time=end_time,
                is_available=settings.get('is_available', True),
                reason=settings.get('reason')
            )
            db.session.add(availability)
            created_count += 1
        
        db.session.commit()
        
        return jsonify({
            'message': 'Weekly schedule set successfully',
            'entries_created': created_count
        }), 200
        
    except ValueError as ve:
        db.session.rollback()
        return jsonify({'error': f'Invalid time format: {str(ve)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
