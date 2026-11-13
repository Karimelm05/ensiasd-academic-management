from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from app.models import ModuleElement, Module, Element, db


def create_module_element():
    """
    Create a new module-element association
    Admin → Module_Element → Create Association
    Links modules to elements with teaching hour breakdown
    """
    try:
        data = parse_request_json()

        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400

        # If module_id missing, use first module
        if not data.get('module_id'):
            first_module = Module.query.first()
            if first_module:
                data['module_id'] = first_module.id
            else:
                return jsonify({'error': 'No module exists; create one first'}), 400
        
        # If element_id missing, use first element
        if not data.get('element_id'):
            first_element = Element.query.first()
            if first_element:
                data['element_id'] = first_element.id
        
        # Verify module exists
        module = Module.query.get(data['module_id'])
        if not module:
            return jsonify({'error': 'Module not found'}), 404
        
        # Verify element exists (can be null)
        if data['element_id']:
            element = Element.query.get(data['element_id'])
            if not element:
                return jsonify({'error': 'Element not found'}), 404
        
        # Check if this module-element association already exists
        existing_me = ModuleElement.query.filter_by(
            module_id=data['module_id'],
            element_id=data['element_id']
        ).first()
        if existing_me:
            return (
                jsonify({'error': 'Association already exists'}),
                400,
            )
        
        # Validate priority level (1-5)
        priority_level = data.get('priority_level', 3)
        if priority_level < 1 or priority_level > 5:
            return (
                jsonify({'error': 'Priority must be between 1 and 5'}),
                400,
            )
        
        # Create module_element
        module_element = ModuleElement(
            module_id=data['module_id'],
            element_id=data['element_id'],
            cours_hours=data.get('cours_hours'),
            td_hours=data.get('td_hours'),
            tp_hours=data.get('tp_hours'),
            priority_level=priority_level,
            preferred_time_slot=data.get('preferred_time_slot')
        )
        
        db.session.add(module_element)
        db.session.commit()
        
        return (
            jsonify({
                'message': 'Module-element created',
                'module_element': _format_module_element(module_element),
            }),
            201,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_all_module_elements():
    """Get all module-element associations"""
    try:
        module_elements = ModuleElement.query.all()
        module_elements_data = []
        for me in module_elements:
            module_elements_data.append(_format_module_element(me))

        return jsonify(module_elements_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_module_element_by_id(module_element_id):
    """Get module-element association by ID"""
    try:
        module_element = ModuleElement.query.get(module_element_id)
        if not module_element:
            return (
                jsonify({'error': 'Module-element not found'}),
                404,
            )
        
        # Get detailed info
        me_data = _format_module_element(module_element)
        
        # Add module details
        if module_element.module:
            me_data['module'] = {
                'id': module_element.module.id,
                'code': module_element.module.code,
                'name': module_element.module.name,
                'credits': module_element.module.credits
            }
        
        # Add element details
        if module_element.element:
            me_data['element'] = {
                'id': module_element.element.id,
                'code': module_element.element.code,
                'name': module_element.element.name,
                'description': module_element.element.description
            }
        
        # Add total hours
        total_hours = 0
        if module_element.cours_hours:
            total_hours += module_element.cours_hours
        if module_element.td_hours:
            total_hours += module_element.td_hours
        if module_element.tp_hours:
            total_hours += module_element.tp_hours
        me_data['total_hours'] = total_hours
        
        # Add professor assignments count
        me_data['total_assignments'] = len(module_element.assignments)

        return jsonify(me_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def update_module_element(module_element_id):
    """Update an existing module-element association"""
    try:
        module_element = ModuleElement.query.get(module_element_id)
        if not module_element:
            return (
                jsonify({'error': 'Module-element not found'}),
                404,
            )
        
        data = parse_request_json()
        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400
        
        # Update module_id if provided
        if 'module_id' in data:
            module = Module.query.get(data['module_id'])
            if not module:
                return (
                    jsonify({'error': 'Module not found'}),
                    404,
                )
            module_element.module_id = data['module_id']
        
        # Update element_id if provided
        if 'element_id' in data:
            if data['element_id']:
                element = Element.query.get(data['element_id'])
                if not element:
                    return (
                        jsonify({'error': 'Element not found'}),
                        404,
                    )
            module_element.element_id = data['element_id']
        
        # Update other fields if provided
        if 'cours_hours' in data:
            module_element.cours_hours = data['cours_hours']
        if 'td_hours' in data:
            module_element.td_hours = data['td_hours']
        if 'tp_hours' in data:
            module_element.tp_hours = data['tp_hours']
        if 'priority_level' in data:
            priority_level = data['priority_level']
            if priority_level < 1 or priority_level > 5:
                return (
                    jsonify({'error': 'Priority must be between 1 and 5'}),
                    400,
                )
            module_element.priority_level = priority_level
        if 'preferred_time_slot' in data:
            module_element.preferred_time_slot = data['preferred_time_slot']
        
        db.session.commit()
        
        return (
            jsonify({
                'message': 'Module-element updated',
                'module_element': _format_module_element(module_element),
            }),
            200,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_module_element(module_element_id):
    """Delete a module-element association"""
    try:
        module_element = ModuleElement.query.get(module_element_id)
        if not module_element:
            return (
                jsonify({'error': 'Module-element not found'}),
                404,
            )
        
        db.session.delete(module_element)
        db.session.commit()
        
        return (
            jsonify({'message': 'Module-element deleted'}),
            200,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_module_elements_by_module(module_id):
    """Get all module-element associations for a specific module"""
    try:
        module = Module.query.get(module_id)
        if not module:
            return jsonify({'error': 'Module not found'}), 404
        
        module_elements = ModuleElement.query.filter_by(
            module_id=module_id
        ).all()
        module_elements_data = []

        for me in module_elements:
            me_data = _format_module_element(me)
            if me.element:
                me_data['element_name'] = me.element.name
                me_data['element_code'] = me.element.code
            module_elements_data.append(me_data)

        return (
            jsonify({
                'module_id': module_id,
                'module_code': module.code,
                'module_name': module.name,
                'module_elements': module_elements_data,
            }),
            200,
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_module_elements_by_element(element_id):
    """Get all module-element associations for a specific element"""
    try:
        element = Element.query.get(element_id)
        if not element:
            return jsonify({'error': 'Element not found'}), 404
        
        module_elements = ModuleElement.query.filter_by(
            element_id=element_id
        ).all()
        module_elements_data = []

        for me in module_elements:
            me_data = _format_module_element(me)
            if me.module:
                me_data['module_name'] = me.module.name
                me_data['module_code'] = me.module.code
            module_elements_data.append(me_data)

        return (
            jsonify({
                'element_id': element_id,
                'element_code': element.code,
                'element_name': element.name,
                'module_elements': module_elements_data,
            }),
            200,
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _format_module_element(module_element):
    """Helper function to format module-element data"""
    return {
        'id': module_element.id,
        'module_id': module_element.module_id,
        'element_id': module_element.element_id,
        'cours_hours': module_element.cours_hours,
        'td_hours': module_element.td_hours,
        'tp_hours': module_element.tp_hours,
        'priority_level': module_element.priority_level,
        'preferred_time_slot': module_element.preferred_time_slot,
        'created_at': module_element.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'updated_at': module_element.updated_at.strftime('%Y-%m-%d %H:%M:%S')
    }
