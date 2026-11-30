from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from app.models import Classroom, Admin, db
from app.utils.validators import ValidationError, validate_positive_int


def create_classroom():
    """
    Create a new classroom
    Admin → Classrooms → Create New
    """
    try:
        data = parse_request_json()
        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400

        # Validate required fields
        if not isinstance(data.get('name'), str) or not data['name'].strip():
            return jsonify({'error': 'name is required and cannot be empty'}), 400
        data['name'] = data['name'].strip()

        if 'capacity' in data and data['capacity'] is not None:
            data['capacity'] = validate_positive_int(data['capacity'], 'capacity')

        # Resolve admin if missing
        if 'admin_id' not in data:
            admin = Admin.query.first()
            if admin:
                data['admin_id'] = admin.id
        else:
            admin = Admin.query.get(data['admin_id'])
        if not admin:
            return jsonify({'error': 'Admin not found'}), 404
        
        # Check if classroom name already exists; if so, append suffix
        original_name = data['name']
        existing_classroom = Classroom.query.filter_by(
            name=data['name']
        ).first()
        if existing_classroom:
            # Make name unique by appending a suffix
            import time
            data['name'] = f"{original_name}_{int(time.time() * 1000) % 10000}"
        
        # Create classroom
        classroom = Classroom(
            name=data['name'],
            capacity=data.get('capacity'),
            building=data.get('building'),
            equipment=data.get('equipment'),
            created_by_admin_id=data['admin_id']
        )
        
        db.session.add(classroom)
        db.session.commit()
        
        return (
            jsonify({
                'message': 'Classroom created successfully',
                'classroom': _format_classroom(classroom),
            }),
            201,
        )
    except ValidationError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_all_classrooms():
    """Get all classrooms"""
    try:
        classrooms = Classroom.query.all()
        classrooms_data = []
        for classroom in classrooms:
            classrooms_data.append(_format_classroom(classroom))

        return jsonify(classrooms_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_classroom_by_id(classroom_id):
    """Get classroom by ID"""
    try:
        classroom = Classroom.query.get(classroom_id)
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404
        
        return jsonify(_format_classroom(classroom)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def update_classroom(classroom_id):
    """Update an existing classroom"""
    try:
        classroom = Classroom.query.get(classroom_id)
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404
        
        data = parse_request_json()
        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400
        
        # Check if name is being changed and if it conflicts
        if 'name' in data:
            if not isinstance(data['name'], str) or not data['name'].strip():
                return jsonify({'error': 'name cannot be empty'}), 400
            data['name'] = data['name'].strip()
            if data['name'] != classroom.name:
                existing_classroom = Classroom.query.filter_by(
                    name=data['name']
                ).first()
                if existing_classroom:
                    return (
                        jsonify({'error': 'Classroom name already exists'}),
                        400,
                    )
                classroom.name = data['name']
        
        # Update other fields if provided
        if 'capacity' in data:
            classroom.capacity = (
                None if data['capacity'] is None
                else validate_positive_int(data['capacity'], 'capacity')
            )
        if 'building' in data:
            classroom.building = data['building']
        if 'equipment' in data:
            classroom.equipment = data['equipment']
        
        db.session.commit()
        
        return (
            jsonify({
                'message': 'Classroom updated successfully',
                'classroom': _format_classroom(classroom),
            }),
            200,
        )
    except ValidationError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_classroom(classroom_id):
    """Delete a classroom"""
    try:
        classroom = Classroom.query.get(classroom_id)
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404
        
        db.session.delete(classroom)
        db.session.commit()

        return (
            jsonify({'message': 'Classroom deleted successfully'}),
            200,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_classrooms_by_building(building):
    """Get all classrooms in a specific building"""
    try:
        classrooms = Classroom.query.filter_by(building=building).all()
        classrooms_data = []
        for classroom in classrooms:
            classrooms_data.append(_format_classroom(classroom))

        return jsonify(classrooms_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_classrooms_by_capacity(min_capacity):
    """Get all classrooms with capacity >= min_capacity"""
    try:
        classrooms = Classroom.query.filter(
            Classroom.capacity >= min_capacity
        ).all()
        classrooms_data = []
        for classroom in classrooms:
            classrooms_data.append(_format_classroom(classroom))

        return jsonify(classrooms_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_available_classrooms():
    """Get classrooms available for scheduling."""
    try:
        classrooms = Classroom.query.all()
        classrooms_data = []
        for classroom in classrooms:
            base = _format_classroom(classroom)
            base['total_schedules'] = len(classroom.schedules)
            base['total_event_schedules'] = len(classroom.event_schedules)
            classrooms_data.append(base)

        return jsonify(classrooms_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _format_classroom(classroom):
    """Helper function to format classroom data"""
    return {
        'id': classroom.id,
        'name': classroom.name,
        'capacity': classroom.capacity,
        'building': classroom.building,
        'equipment': classroom.equipment,
        'created_by_admin_id': classroom.created_by_admin_id,
        'created_at': classroom.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'updated_at': classroom.updated_at.strftime('%Y-%m-%d %H:%M:%S')
    }
