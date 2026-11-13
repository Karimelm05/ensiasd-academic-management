from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from datetime import datetime
from app.models import AcademicSession, Admin, User, Notification, db


def create_academic_session():
    """
    Create a new academic session
    Admin → Academic Sessions → Create New
    """
    try:
        data = parse_request_json()

        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400

        # Validate required fields. Accept minimal payload from OpenAPI (name, active)
        # If only 'name' or 'active' provided, fill missing fields with sensible defaults.
        if 'name' not in data and 'academic_year' not in data:
            return jsonify({'error': 'name or academic_year is required'}), 400

        # Fill defaults
        admin = None
        if 'admin_id' in data:
            admin = Admin.query.get(data['admin_id'])
        else:
            admin = Admin.query.first()
            if admin:
                data['admin_id'] = admin.id

        # Derive academic_year from name if provided like '2025-2026'
        if 'academic_year' not in data and 'name' in data:
            data['academic_year'] = data['name']

        # Default start/end dates if missing
        try:
            if 'start_date' not in data or 'end_date' not in data:
                today = datetime.now().date()
                data.setdefault('start_date', today.strftime('%Y-%m-%d'))
                data.setdefault('end_date', (today.replace(year=today.year + 1)).strftime('%Y-%m-%d'))
        except Exception:
            pass
        
        # Parse dates
        try:
            start_date = datetime.strptime(
                data['start_date'], '%Y-%m-%d'
            ).date()
            end_date = datetime.strptime(
                data['end_date'], '%Y-%m-%d'
            ).date()
        except ValueError:
            return (
                jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}),
                400,
            )
        
        # Validate dates
        if start_date >= end_date:
            return (
                jsonify({'error': 'Start date must be before end date'}),
                400,
            )
        
        # Verify admin exists
        admin = Admin.query.get(data['admin_id']) if data.get('admin_id') else None
        if data.get('admin_id') and not admin:
            return jsonify({'error': 'Admin not found'}), 404
        
        # If is_active is true, deactivate all other sessions
        is_active = data.get('is_active', False)
        if is_active:
            AcademicSession.query.update({'is_active': False})
        
        # Create academic session
        academic_session = AcademicSession(
            name=data['name'],
            academic_year=data['academic_year'],
            start_date=start_date,
            end_date=end_date,
            is_active=is_active,
            created_by_admin_id=data.get('admin_id')
        )
        
        db.session.add(academic_session)
        db.session.commit()
        
        # Send notification to all users
        if data.get('send_notification', True):
            _send_session_notification(academic_session)
        
        return jsonify({
            'message': 'Academic session created successfully',
            'academic_session': _format_academic_session(academic_session)
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_all_academic_sessions():
    """Get all academic sessions"""
    try:
        sessions = AcademicSession.query.all()
        sessions_data = []
        for session in sessions:
            sessions_data.append(_format_academic_session(session))

        return jsonify(sessions_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_academic_session_by_id(session_id):
    """Get academic session by ID"""
    try:
        session = AcademicSession.query.get(session_id)
        if not session:
            return jsonify({'error': 'Academic session not found'}), 404
        
        return jsonify(_format_academic_session(session)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_active_academic_session():
    """Get currently active academic session"""
    try:
        session = AcademicSession.query.filter_by(is_active=True).first()
        if not session:
            return jsonify({'message': 'No active academic session'}), 404
        
        return jsonify(_format_academic_session(session)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def update_academic_session(session_id):
    """Update an existing academic session"""
    try:
        session = AcademicSession.query.get(session_id)
        if not session:
            return jsonify({'error': 'Academic session not found'}), 404
        
        data = parse_request_json()
        
        # Update fields if provided
        if 'name' in data:
            session.name = data['name']
        if 'academic_year' in data:
            session.academic_year = data['academic_year']
        if 'start_date' in data:
            try:
                session.start_date = datetime.strptime(
                    data['start_date'], '%Y-%m-%d'
                ).date()
            except ValueError:
                return (
                    jsonify({
                        'error': 'Invalid start_date format. Use YYYY-MM-DD'
                    }),
                    400,
                )
        if 'end_date' in data:
            try:
                session.end_date = datetime.strptime(
                    data['end_date'], '%Y-%m-%d'
                ).date()
            except ValueError:
                return (
                    jsonify({
                        'error': 'Invalid end_date format. Use YYYY-MM-DD'
                    }),
                    400,
                )
        
        # Handle is_active update
        if 'is_active' in data:
            if data['is_active']:
                # Deactivate all other sessions
                other_sessions = AcademicSession.query.filter(
                    AcademicSession.id != session_id
                )
                other_sessions.update({'is_active': False})
            session.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Academic session updated successfully',
            'academic_session': _format_academic_session(session)
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_academic_session(session_id):
    """Delete an academic session"""
    try:
        session = AcademicSession.query.get(session_id)
        if not session:
            return jsonify({'error': 'Academic session not found'}), 404
        
        db.session.delete(session)
        db.session.commit()
        
        return (
            jsonify({'message': 'Academic session deleted successfully'}),
            200,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def _format_academic_session(session):
    """Helper function to format academic session data"""
    return {
        'id': session.id,
        'name': session.name,
        'academic_year': session.academic_year,
        'start_date': session.start_date.strftime('%Y-%m-%d'),
        'end_date': session.end_date.strftime('%Y-%m-%d'),
        'is_active': session.is_active,
        'created_by_admin_id': session.created_by_admin_id,
        'created_at': session.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'updated_at': session.updated_at.strftime('%Y-%m-%d %H:%M:%S')
    }


def _send_session_notification(session):
    """Helper function to send notification to all users about new session"""
    try:
        users = User.query.all()
        for user in users:
            notification = Notification(
                user_id=user.id,
                title=f'New Academic Session: {session.name}',
                type='academic_session',
                is_read=False
            )
            db.session.add(notification)
        db.session.commit()
    except Exception as e:
        print(f"Error sending notifications: {str(e)}")
