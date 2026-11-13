from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from app import db
from app.models import ProfessorType


def get_all_professor_types():
    """
    Get all professor types
    """
    try:
        professor_types = ProfessorType.query.all()
        
        result = []
        for pt in professor_types:
            result.append({
                'id': pt.id,
                'name': pt.name,
                'max_hours': pt.max_hours,
                'tp_hours_weight': pt.tp_hours_weight,
                'cours_hours_weight': pt.cours_hours_weight,
                'td_hours_weight': pt.td_hours_weight,
                'hourly_cost': pt.hourly_cost,
                'is_vacataire': pt.is_vacataire,
                'description': pt.description,
                'created_at': pt.created_at.isoformat()
                if pt.created_at else None,
                'updated_at': pt.updated_at.isoformat()
                if pt.updated_at else None
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_professor_type():
    """
    Create a new professor type
    Expected JSON payload:
    {
        "name": "Professeur Assistant",
        "max_hours": 10,
        "tp_hours_weight": 1.0,
        "cours_hours_weight": 1.0,
        "td_hours_weight": 1.5,
        "hourly_cost": 150.0,
        "is_vacataire": true,
        "description": "Part-time assistant professor",
        "created_by_admin_id": 1
    }
    """
    try:
        data = parse_request_json()
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({'error': 'Name is required'}), 400
        # Provide defaults for numeric fields if not provided by the client
        if data.get('max_hours') is None:
            data['max_hours'] = 20
        if data.get('tp_hours_weight') is None:
            data['tp_hours_weight'] = 1.0
        if data.get('cours_hours_weight') is None:
            data['cours_hours_weight'] = 1.0
        if data.get('td_hours_weight') is None:
            data['td_hours_weight'] = 1.5
        if data.get('hourly_cost') is None:
            data['hourly_cost'] = 0.0
        
        # Check if name already exists
        existing = ProfessorType.query.filter_by(name=data['name']).first()
        if existing:
            return jsonify({
                'error': 'Professor type with this name already exists'
            }), 400
        
        # Create new professor type
        professor_type = ProfessorType(
            name=data['name'],
            max_hours=data['max_hours'],
            tp_hours_weight=data.get('tp_hours_weight', 1.0),
            cours_hours_weight=data.get('cours_hours_weight', 1.0),
            td_hours_weight=data.get('td_hours_weight', 1.5),
            hourly_cost=data.get('hourly_cost', 0.0),
            is_vacataire=data.get('is_vacataire', False),
            description=data.get('description'),
            created_by_admin_id=data.get('created_by_admin_id')
        )
        
        db.session.add(professor_type)
        db.session.commit()
        
        return jsonify({
            'message': 'Professor type created successfully',
            'professor_type': {
                'id': professor_type.id,
                'name': professor_type.name,
                'max_hours': professor_type.max_hours,
                'tp_hours_weight': professor_type.tp_hours_weight,
                'cours_hours_weight': professor_type.cours_hours_weight,
                'td_hours_weight': professor_type.td_hours_weight,
                'hourly_cost': professor_type.hourly_cost,
                'is_vacataire': professor_type.is_vacataire,
                'description': professor_type.description
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_professor_type_by_id(professor_type_id):
    """
    Get a specific professor type by ID
    """
    try:
        professor_type = ProfessorType.query.get(professor_type_id)
        
        if not professor_type:
            return jsonify({'error': 'Professor type not found'}), 404
        
        return jsonify({
            'id': professor_type.id,
            'name': professor_type.name,
            'max_hours': professor_type.max_hours,
            'tp_hours_weight': professor_type.tp_hours_weight,
            'cours_hours_weight': professor_type.cours_hours_weight,
            'td_hours_weight': professor_type.td_hours_weight,
            'hourly_cost': professor_type.hourly_cost,
            'is_vacataire': professor_type.is_vacataire,
            'description': professor_type.description,
            'professor_count': len(professor_type.professors),
            'created_at': professor_type.created_at.isoformat()
            if professor_type.created_at else None,
            'updated_at': professor_type.updated_at.isoformat()
            if professor_type.updated_at else None
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def update_professor_type(professor_type_id):
    """
    Update a professor type
    """
    try:
        professor_type = ProfessorType.query.get(professor_type_id)
        
        if not professor_type:
            return jsonify({'error': 'Professor type not found'}), 404
        
        data = parse_request_json()
        
        # Check if name is being changed and if it conflicts
        if 'name' in data and data['name'] != professor_type.name:
            existing = ProfessorType.query.filter_by(name=data['name']).first()
            if existing:
                return jsonify({
                    'error': 'Professor type with this name already exists'
                }), 400
        
        # Update fields
        if 'name' in data:
            professor_type.name = data['name']
        if 'max_hours' in data:
            professor_type.max_hours = data['max_hours']
        if 'tp_hours_weight' in data:
            professor_type.tp_hours_weight = data['tp_hours_weight']
        if 'cours_hours_weight' in data:
            professor_type.cours_hours_weight = data['cours_hours_weight']
        if 'td_hours_weight' in data:
            professor_type.td_hours_weight = data['td_hours_weight']
        if 'hourly_cost' in data:
            professor_type.hourly_cost = data['hourly_cost']
        if 'is_vacataire' in data:
            professor_type.is_vacataire = data['is_vacataire']
        if 'description' in data:
            professor_type.description = data['description']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Professor type updated successfully',
            'professor_type': {
                'id': professor_type.id,
                'name': professor_type.name,
                'max_hours': professor_type.max_hours,
                'tp_hours_weight': professor_type.tp_hours_weight,
                'cours_hours_weight': professor_type.cours_hours_weight,
                'td_hours_weight': professor_type.td_hours_weight,
                'hourly_cost': professor_type.hourly_cost,
                'is_vacataire': professor_type.is_vacataire,
                'description': professor_type.description
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_professor_type(professor_type_id):
    """
    Delete a professor type
    """
    try:
        professor_type = ProfessorType.query.get(professor_type_id)
        
        if not professor_type:
            return jsonify({'error': 'Professor type not found'}), 404
        
        db.session.delete(professor_type)
        db.session.commit()
        
        return jsonify({'message': 'Professor type deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
