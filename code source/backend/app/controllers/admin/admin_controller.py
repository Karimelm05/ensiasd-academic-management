from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from werkzeug.security import check_password_hash
from app.models import (
    User,
    Admin,
    Professor,
    Student,
    Classroom,
    AcademicSession,
    ScheduleConflict,
    Event,
)
from datetime import datetime, timedelta
from app.utils.auth import create_token


def admin_login():
    """
    Admin login endpoint
    Verifies credentials for users with type = 'admin'
    """
    try:
        data = parse_request_json()
        # Accept either 'email' or 'username' (OpenAPI uses username)
        email = data.get('email') or data.get('username')
        password = data.get('password')

        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Find user with email and type = 'admin'
        user = User.query.filter_by(email=email, type='admin').first()
        
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Verify password (assuming password is hashed)
        if not check_password_hash(user.password, password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Get admin details
        admin = Admin.query.filter_by(user_id=user.id).first()
        
        return jsonify({
            'message': 'Login successful',
            'token': create_token(user),
            'admin': {
                'id': admin.id,
                'user_id': user.id,
                'name': user.name,
                'email': user.email,
                'department': admin.department,
                'permissions': admin.permissions
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_logs():
    """
    Get system logs from .logs.txt
    """
    import os
    from flask import current_app
    
    try:
        log_file = os.path.join(current_app.root_path, '..', '.logs.txt')
        
        if not os.path.exists(log_file):
            return jsonify({'logs': []}), 200
            
        with open(log_file, 'r') as f:
            # Read last 1000 lines to avoid memory issues if file is huge
            lines = f.readlines()
            # Return last 1000 lines
            return jsonify({'logs': lines[-1000:]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_admin_dashboard():
    """
    Admin dashboard displaying:
    - Total professors, students, classrooms
    - Current academic session status
    - Timetable generation status
    - Unresolved conflicts
    - Upcoming events
    """
    try:
        # Count statistics
        total_professors = Professor.query.count()
        total_students = Student.query.count()
        total_classrooms = Classroom.query.count()
        
        # Get current active academic session
        active_session = AcademicSession.query.filter_by(
            is_active=True
        ).first()
        current_session_info = None
        if active_session:
            current_session_info = {
                'id': active_session.id,
                'name': active_session.name,
                'academic_year': active_session.academic_year,
                'start_date': active_session.start_date.strftime('%Y-%m-%d'),
                'end_date': active_session.end_date.strftime('%Y-%m-%d'),
                'is_active': active_session.is_active
            }
        
        # Get unresolved conflicts
        unresolved_conflicts = ScheduleConflict.query.filter(
            ScheduleConflict.resolution_status.in_(['pending'])
        ).count()
        
        # Get upcoming events (next 7 days)
        today = datetime.now().date()
        next_week = today + timedelta(days=7)
        upcoming_events = Event.query.filter(
            Event.date >= today,
            Event.date <= next_week
        ).all()
        
        upcoming_events_list = []
        for event in upcoming_events:
            date_str = (
                event.date.strftime('%Y-%m-%d') if event.date else None
            )
            upcoming_events_list.append({
                'id': event.id,
                'name': event.name,
                'type': event.type,
                'date': date_str,
                'status': event.status,
            })
        
        return jsonify({
            'statistics': {
                'total_professors': total_professors,
                'total_students': total_students,
                'total_classrooms': total_classrooms
            },
            'current_academic_session': current_session_info,
            'unresolved_conflicts': unresolved_conflicts,
            'upcoming_events': upcoming_events_list
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_admin_by_id(admin_id):
    """Get admin details by ID"""
    try:
        admin = Admin.query.get(admin_id)
        if not admin:
            return jsonify({'error': 'Admin not found'}), 404
        
        user = User.query.get(admin.user_id)
        
        return jsonify({
            'id': admin.id,
            'user_id': user.id,
            'name': user.name,
            'email': user.email,
            'department': admin.department,
            'permissions': admin.permissions
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
