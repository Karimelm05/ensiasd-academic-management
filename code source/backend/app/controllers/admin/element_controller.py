from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from app.models import Element, db


def create_element():
    """
    Create a new element (reusable across modules)
    Admin → Elements → Create New
    """
    try:
        data = parse_request_json()

        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400

        # Validate required fields (allow missing 'code' and derive from name)
        if 'name' not in data or not data.get('name'):
            return jsonify({'error': 'name is required'}), 400

        # Derive code from name if not provided
        if 'code' not in data or not data.get('code'):
            base = ''.join([w[0] for w in data['name'].split() if w])[:8].upper()
            candidate = base
            suffix = 1
            while Element.query.filter_by(code=candidate).first():
                candidate = f"{base}_{suffix}"
                suffix += 1
            data['code'] = candidate
        
        # Check if element code already exists
        existing_element = Element.query.filter_by(
            code=data['code']
        ).first()
        if existing_element:
            return (
                jsonify({'error': 'Element with this code already exists'}),
                400,
            )
        
        # Create element
        element = Element(
            code=data['code'],
            name=data['name'],
            description=data.get('description')
        )
        
        db.session.add(element)
        db.session.commit()
        
        return (
            jsonify({
                'message': 'Element created successfully',
                'element': _format_element(element),
            }),
            201,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_all_elements():
    """Get all elements"""
    try:
        elements = Element.query.all()
        elements_data = []
        for element in elements:
            elements_data.append(_format_element(element))

        return jsonify(elements_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_element_by_id(element_id):
    """Get element by ID"""
    try:
        element = Element.query.get(element_id)
        if not element:
            return jsonify({'error': 'Element not found'}), 404
        
        # Get detailed info
        element_data = _format_element(element)

        # Add usage count (how many modules use this element)
        element_data['usage_count'] = len(element.module_elements)

        return jsonify(element_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def update_element(element_id):
    """Update an existing element"""
    try:
        element = Element.query.get(element_id)
        if not element:
            return jsonify({'error': 'Element not found'}), 404
        
        data = parse_request_json()
        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400
        
        # Check if code is being changed and if it conflicts
        if 'code' in data and data['code'] != element.code:
            existing_element = Element.query.filter_by(
                code=data['code']
            ).first()
            if existing_element:
                return (
                    jsonify({'error': 'Element code already exists'}),
                    400,
                )
            element.code = data['code']
        
        # Update other fields if provided
        if 'name' in data:
            element.name = data['name']
        if 'description' in data:
            element.description = data['description']
        
        db.session.commit()
        
        return (
            jsonify({
                'message': 'Element updated successfully',
                'element': _format_element(element),
            }),
            200,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_element(element_id):
    """Delete an element"""
    try:
        element = Element.query.get(element_id)
        if not element:
            return jsonify({'error': 'Element not found'}), 404
        
        db.session.delete(element)
        db.session.commit()
        
        return jsonify({'message': 'Element deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_element_usage(element_id):
    """Get all modules that use this element"""
    try:
        element = Element.query.get(element_id)
        if not element:
            return jsonify({'error': 'Element not found'}), 404
        
        usage_data = []
        for me in element.module_elements:
            usage_data.append({
                'module_element_id': me.id,
                'module_id': me.module_id,
                'module_code': me.module.code,
                'module_name': me.module.name,
                'cours_hours': me.cours_hours,
                'td_hours': me.td_hours,
                'tp_hours': me.tp_hours,
            })

        return (
            jsonify({
                'element_id': element_id,
                'element_code': element.code,
                'element_name': element.name,
                'usage': usage_data,
            }),
            200,
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def search_elements(query):
    """Search elements by name or code"""
    try:
        elements = Element.query.filter(
            (Element.name.ilike(f'%{query}%')) |
            (Element.code.ilike(f'%{query}%'))
        ).all()

        elements_data = []
        for element in elements:
            elements_data.append(_format_element(element))

        return jsonify(elements_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _format_element(element):
    """Helper function to format element data"""
    return {
        'id': element.id,
        'code': element.code,
        'name': element.name,
        'description': element.description,
        'created_at': element.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'updated_at': element.updated_at.strftime('%Y-%m-%d %H:%M:%S')
    }
