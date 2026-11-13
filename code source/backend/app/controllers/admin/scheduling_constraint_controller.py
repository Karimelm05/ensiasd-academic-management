"""
Scheduling Constraint Controller
Manages global, professor, classroom, and student group constraints
"""
from flask import request, jsonify
from app import db
from app.models import SchedulingConstraint, Admin
from datetime import datetime
import json


def get_all_constraints():
    """Get all scheduling constraints"""
    try:
        constraints = db.session.query(SchedulingConstraint).all()
        
        result = []
        for constraint in constraints:
            result.append({
                'id': constraint.id,
                'constraint_type': constraint.constraint_type,
                'name': constraint.name,
                'description': constraint.description,
                'working_days': json.loads(constraint.working_days) if constraint.working_days else None,
                'time_slot_start': constraint.time_slot_start.strftime('%H:%M') if constraint.time_slot_start else None,
                'time_slot_end': constraint.time_slot_end.strftime('%H:%M') if constraint.time_slot_end else None,
                'break_time_start': constraint.break_time_start.strftime('%H:%M') if constraint.break_time_start else None,
                'break_time_end': constraint.break_time_end.strftime('%H:%M') if constraint.break_time_end else None,
                'session_duration_options': json.loads(constraint.session_duration_options) if constraint.session_duration_options else None,
                'max_daily_hours_student': constraint.max_daily_hours_student,
                'min_break_between_sessions': constraint.min_break_between_sessions,
                'rules': json.loads(constraint.rules) if constraint.rules else None,
                'is_active': constraint.is_active,
                'priority': constraint.priority,
                'created_at': constraint.created_at.isoformat() if constraint.created_at else None
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_constraint_by_id(constraint_id):
    """Get constraint by ID"""
    try:
        constraint = db.session.query(SchedulingConstraint).get(constraint_id)
        
        if not constraint:
            return jsonify({'error': 'Constraint not found'}), 404
        
        return jsonify({
            'id': constraint.id,
            'constraint_type': constraint.constraint_type,
            'name': constraint.name,
            'description': constraint.description,
            'working_days': json.loads(constraint.working_days) if constraint.working_days else None,
            'time_slot_start': constraint.time_slot_start.strftime('%H:%M') if constraint.time_slot_start else None,
            'time_slot_end': constraint.time_slot_end.strftime('%H:%M') if constraint.time_slot_end else None,
            'break_time_start': constraint.break_time_start.strftime('%H:%M') if constraint.break_time_start else None,
            'break_time_end': constraint.break_time_end.strftime('%H:%M') if constraint.break_time_end else None,
            'session_duration_options': json.loads(constraint.session_duration_options) if constraint.session_duration_options else None,
            'max_daily_hours_student': constraint.max_daily_hours_student,
            'min_break_between_sessions': constraint.min_break_between_sessions,
            'rules': json.loads(constraint.rules) if constraint.rules else None,
            'is_active': constraint.is_active,
            'priority': constraint.priority,
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_constraint():
    """Create a new scheduling constraint"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        if 'constraint_type' not in data or 'name' not in data:
            return jsonify({'error': 'constraint_type and name are required'}), 400
        
        # Parse time fields
        time_slot_start = None
        time_slot_end = None
        break_time_start = None
        break_time_end = None
        
        if 'time_slot_start' in data:
            time_slot_start = datetime.strptime(data['time_slot_start'], '%H:%M').time()
        if 'time_slot_end' in data:
            time_slot_end = datetime.strptime(data['time_slot_end'], '%H:%M').time()
        if 'break_time_start' in data:
            break_time_start = datetime.strptime(data['break_time_start'], '%H:%M').time()
        if 'break_time_end' in data:
            break_time_end = datetime.strptime(data['break_time_end'], '%H:%M').time()
        
        constraint = SchedulingConstraint(
            constraint_type=data['constraint_type'],
            name=data['name'],
            description=data.get('description'),
            working_days=json.dumps(data['working_days']) if 'working_days' in data else None,
            time_slot_start=time_slot_start,
            time_slot_end=time_slot_end,
            break_time_start=break_time_start,
            break_time_end=break_time_end,
            session_duration_options=json.dumps(data['session_duration_options']) if 'session_duration_options' in data else None,
            max_daily_hours_student=data.get('max_daily_hours_student'),
            min_break_between_sessions=data.get('min_break_between_sessions'),
            rules=json.dumps(data['rules']) if 'rules' in data else None,
            is_active=data.get('is_active', True),
            priority=data.get('priority', 5),
            created_by_admin_id=data.get('created_by_admin_id')
        )
        
        db.session.add(constraint)
        db.session.commit()
        
        return jsonify({
            'message': 'Constraint created successfully',
            'constraint_id': constraint.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def update_constraint(constraint_id):
    """Update an existing constraint"""
    try:
        constraint = db.session.query(SchedulingConstraint).get(constraint_id)
        
        if not constraint:
            return jsonify({'error': 'Constraint not found'}), 404
        
        data = request.get_json()
        
        if 'constraint_type' in data:
            constraint.constraint_type = data['constraint_type']
        if 'name' in data:
            constraint.name = data['name']
        if 'description' in data:
            constraint.description = data['description']
        if 'working_days' in data:
            constraint.working_days = json.dumps(data['working_days'])
        if 'time_slot_start' in data:
            constraint.time_slot_start = datetime.strptime(data['time_slot_start'], '%H:%M').time()
        if 'time_slot_end' in data:
            constraint.time_slot_end = datetime.strptime(data['time_slot_end'], '%H:%M').time()
        if 'break_time_start' in data:
            constraint.break_time_start = datetime.strptime(data['break_time_start'], '%H:%M').time()
        if 'break_time_end' in data:
            constraint.break_time_end = datetime.strptime(data['break_time_end'], '%H:%M').time()
        if 'session_duration_options' in data:
            constraint.session_duration_options = json.dumps(data['session_duration_options'])
        if 'max_daily_hours_student' in data:
            constraint.max_daily_hours_student = data['max_daily_hours_student']
        if 'min_break_between_sessions' in data:
            constraint.min_break_between_sessions = data['min_break_between_sessions']
        if 'rules' in data:
            constraint.rules = json.dumps(data['rules'])
        if 'is_active' in data:
            constraint.is_active = data['is_active']
        if 'priority' in data:
            constraint.priority = data['priority']
        
        db.session.commit()
        
        return jsonify({'message': 'Constraint updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_constraint(constraint_id):
    """Delete a constraint"""
    try:
        constraint = db.session.query(SchedulingConstraint).get(constraint_id)
        
        if not constraint:
            return jsonify({'error': 'Constraint not found'}), 404
        
        db.session.delete(constraint)
        db.session.commit()
        
        return jsonify({'message': 'Constraint deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_global_constraint():
    """Get the active global constraint (should be only one)"""
    try:
        constraint = db.session.query(SchedulingConstraint).filter_by(
            constraint_type='global',
            is_active=True
        ).first()
        
        if not constraint:
            return jsonify({'error': 'No active global constraint found'}), 404
        
        return jsonify({
            'id': constraint.id,
            'name': constraint.name,
            'description': constraint.description,
            'working_days': json.loads(constraint.working_days) if constraint.working_days else ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'],
            'time_slot_start': constraint.time_slot_start.strftime('%H:%M') if constraint.time_slot_start else '08:00',
            'time_slot_end': constraint.time_slot_end.strftime('%H:%M') if constraint.time_slot_end else '18:00',
            'break_time_start': constraint.break_time_start.strftime('%H:%M') if constraint.break_time_start else '12:00',
            'break_time_end': constraint.break_time_end.strftime('%H:%M') if constraint.break_time_end else '14:00',
            'session_duration_options': json.loads(constraint.session_duration_options) if constraint.session_duration_options else [1.5, 2.0],
            'max_daily_hours_student': constraint.max_daily_hours_student or 6.0,
            'min_break_between_sessions': constraint.min_break_between_sessions or 0.5,
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_default_global_constraint():
    """Create default global constraint if none exists"""
    try:
        # Check if global constraint already exists
        existing = db.session.query(SchedulingConstraint).filter_by(
            constraint_type='global'
        ).first()
        
        if existing:
            return jsonify({'message': 'Global constraint already exists'}), 200
        
        constraint = SchedulingConstraint(
            constraint_type='global',
            name='Default Global Constraints',
            description='Default scheduling constraints for the system',
            working_days=json.dumps(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']),
            time_slot_start=datetime.strptime('08:00', '%H:%M').time(),
            time_slot_end=datetime.strptime('18:00', '%H:%M').time(),
            break_time_start=datetime.strptime('12:00', '%H:%M').time(),
            break_time_end=datetime.strptime('14:00', '%H:%M').time(),
            session_duration_options=json.dumps([1.5, 2.0]),
            max_daily_hours_student=6.0,
            min_break_between_sessions=0.5,
            is_active=True,
            priority=10
        )
        
        db.session.add(constraint)
        db.session.commit()
        
        return jsonify({
            'message': 'Default global constraint created successfully',
            'constraint_id': constraint.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
