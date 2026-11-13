from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from app.models import Module, Admin, Major, ModuleElement, ProfessorModuleElement, Professor, Element, db


def create_module():
    """
    Create a new module with optional elements and professor assignments
    Admin → Modules → Create New
    """
    try:
        data = parse_request_json()
        
        # Validate required fields
        if 'name' not in data:
            return jsonify({'error': 'name is required'}), 400
        
        # If major_id missing, use first major as default
        if 'major_id' not in data or not data.get('major_id'):
            first_major = Major.query.first()
            if first_major:
                data['major_id'] = first_major.id
            else:
                return jsonify({'error': 'No major exists; create one first'}), 400
        
        # Auto-generate code if not provided
        if 'code' not in data or not data.get('code'):
            base = ''.join([w[0] for w in data['name'].split() if w])[:6].upper()
            candidate = base
            suffix = 1
            while Module.query.filter_by(code=candidate).first():
                candidate = f"{base}_{suffix}"
                suffix += 1
            data['code'] = candidate
        
        # If admin_id missing, use first admin as default
        if 'created_by_admin_id' not in data or not data.get('created_by_admin_id'):
            first_admin = Admin.query.first()
            if first_admin:
                data['created_by_admin_id'] = first_admin.id
            else:
                return jsonify({'error': 'No admin exists'}), 400
        
        # Verify admin exists
        admin = Admin.query.get(data['created_by_admin_id'])
        if not admin:
            return jsonify({'error': 'Admin not found'}), 404
        
        # Verify major exists
        major = Major.query.get(data['major_id'])
        if not major:
            return jsonify({'error': 'Major not found'}), 404
        
        # Check if module code already exists
        existing_module = Module.query.filter_by(code=data['code']).first()
        if existing_module:
            return jsonify({'error': 'Module with this code already exists'}), 400
        
        # Create module
        module = Module(
            code=data['code'],
            name=data['name'],
            description=data.get('description'),
            credits=data.get('credits'),
            major_id=data['major_id'],
            created_by_admin_id=data['created_by_admin_id']
        )
        
        db.session.add(module)
        db.session.flush()  # Get module.id without committing
        
        # Handle elements array (if module has elements)
        if 'elements' in data and isinstance(data['elements'], list):
            for elem_data in data['elements']:
                # Create ModuleElement entry
                module_element = ModuleElement(
                    module_id=module.id,
                    element_id=elem_data.get('element_id'),  # Can be None for direct module teaching
                    cours_hours=elem_data.get('cours_hours', 0),
                    td_hours=elem_data.get('td_hours', 0),
                    tp_hours=elem_data.get('tp_hours', 0),
                    priority_level=elem_data.get('priority_level', 3)
                )
                db.session.add(module_element)
                db.session.flush()  # Get module_element.id
                
                # Handle professor assignments for this element
                professors = elem_data.get('professors', {})
                for session_type in ['cours', 'td', 'tp']:
                    prof_id = professors.get(session_type)
                    if prof_id:
                        # Verify professor exists
                        professor = Professor.query.get(prof_id)
                        if professor:
                            assignment = ProfessorModuleElement(
                                module_element_id=module_element.id,
                                professor_id=prof_id,
                                type=session_type
                            )
                            db.session.add(assignment)
        
        # Handle direct module teaching (no elements)
        elif 'cours_hours' in data or 'td_hours' in data or 'tp_hours' in data:
            # Create a ModuleElement with element_id=NULL (direct module teaching)
            module_element = ModuleElement(
                module_id=module.id,
                element_id=None,  # NULL means direct module teaching
                cours_hours=data.get('cours_hours', 0),
                td_hours=data.get('td_hours', 0),
                tp_hours=data.get('tp_hours', 0),
                priority_level=data.get('priority_level', 3)
            )
            db.session.add(module_element)
            db.session.flush()
            
            # Handle professor assignments for direct teaching
            professors = data.get('professors', {})
            for session_type in ['cours', 'td', 'tp']:
                prof_id = professors.get(session_type)
                if prof_id:
                    professor = Professor.query.get(prof_id)
                    if professor:
                        assignment = ProfessorModuleElement(
                            module_element_id=module_element.id,
                            professor_id=prof_id,
                            type=session_type
                        )
                        db.session.add(assignment)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Module created successfully',
            'module': _format_module(module)
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_all_modules():
    """Get all modules"""
    try:
        modules = Module.query.all()
        modules_data = [_format_module(module) for module in modules]
        return jsonify(modules_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_module_by_id(module_id):
    """Get module by ID with detailed information"""
    try:
        module = Module.query.get(module_id)
        if not module:
            return jsonify({'error': 'Module not found'}), 404
        
        # Get detailed info
        module_data = _format_module(module)
        
        # Add major details
        if module.major:
            module_data['major'] = {
                'id': module.major.id,
                'name': module.major.name,
                'semester': module.major.semester
            }
        
        # Add module elements count
        module_data['total_elements'] = len(module.module_elements)
        
        return jsonify(module_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def update_module(module_id):
    """Update an existing module with elements and professors"""
    try:
        module = Module.query.get(module_id)
        if not module:
            return jsonify({'error': 'Module not found'}), 404
        
        data = parse_request_json()
        
        # Check if code is being changed and if it conflicts
        if 'code' in data and data['code'] != module.code:
            existing_module = Module.query.filter_by(code=data['code']).first()
            if existing_module:
                return jsonify({'error': 'Module with this code already exists'}), 400
            module.code = data['code']
        
        # Update basic fields if provided
        if 'name' in data:
            module.name = data['name']
        if 'description' in data:
            module.description = data['description']
        if 'credits' in data:
            module.credits = data['credits']
        if 'major_id' in data:
            major = Major.query.get(data['major_id'])
            if not major:
                return jsonify({'error': 'Major not found'}), 404
            module.major_id = data['major_id']
        
        # Handle elements update if provided
        if 'elements' in data or 'cours_hours' in data:
            # Delete existing module elements and their professor assignments
            for me in module.module_elements:
                db.session.delete(me)  # Cascade will delete assignments
            db.session.flush()
            
            # Add new elements
            if 'elements' in data and isinstance(data['elements'], list):
                for elem_data in data['elements']:
                    module_element = ModuleElement(
                        module_id=module.id,
                        element_id=elem_data.get('element_id'),
                        cours_hours=elem_data.get('cours_hours', 0),
                        td_hours=elem_data.get('td_hours', 0),
                        tp_hours=elem_data.get('tp_hours', 0),
                        priority_level=elem_data.get('priority_level', 3)
                    )
                    db.session.add(module_element)
                    db.session.flush()
                    
                    # Add professor assignments
                    professors = elem_data.get('professors', {})
                    for session_type in ['cours', 'td', 'tp']:
                        prof_id = professors.get(session_type)
                        if prof_id:
                            professor = Professor.query.get(prof_id)
                            if professor:
                                assignment = ProfessorModuleElement(
                                    module_element_id=module_element.id,
                                    professor_id=prof_id,
                                    type=session_type
                                )
                                db.session.add(assignment)
            
            # Handle direct module teaching (no elements)
            elif 'cours_hours' in data or 'td_hours' in data or 'tp_hours' in data:
                module_element = ModuleElement(
                    module_id=module.id,
                    element_id=None,
                    cours_hours=data.get('cours_hours', 0),
                    td_hours=data.get('td_hours', 0),
                    tp_hours=data.get('tp_hours', 0),
                    priority_level=data.get('priority_level', 3)
                )
                db.session.add(module_element)
                db.session.flush()
                
                professors = data.get('professors', {})
                for session_type in ['cours', 'td', 'tp']:
                    prof_id = professors.get(session_type)
                    if prof_id:
                        professor = Professor.query.get(prof_id)
                        if professor:
                            assignment = ProfessorModuleElement(
                                module_element_id=module_element.id,
                                professor_id=prof_id,
                                type=session_type
                            )
                            db.session.add(assignment)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Module updated successfully',
            'module': _format_module(module)
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_module(module_id):
    """Delete a module"""
    try:
        module = Module.query.get(module_id)
        if not module:
            return jsonify({'error': 'Module not found'}), 404
        
        db.session.delete(module)
        db.session.commit()
        
        return jsonify({'message': 'Module deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_modules_by_major(major_id):
    """Get all modules for a specific major"""
    try:
        major = Major.query.get(major_id)
        if not major:
            return jsonify({'error': 'Major not found'}), 404
        
        modules = Module.query.filter_by(major_id=major_id).all()
        modules_data = [_format_module(module) for module in modules]
        
        return jsonify({
            'major_id': major_id,
            'major_name': major.name,
            'modules': modules_data
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_module_elements(module_id):
    """Get all module elements for a specific module"""
    try:
        module = Module.query.get(module_id)
        if not module:
            return jsonify({'error': 'Module not found'}), 404
        
        module_elements_data = [{
            'id': me.id,
            'element_id': me.element_id,
            'element_name': me.element.name if me.element else None,
            'element_code': me.element.code if me.element else None,
            'cours_hours': me.cours_hours,
            'td_hours': me.td_hours,
            'tp_hours': me.tp_hours,
            'priority_level': me.priority_level,
            'preferred_time_slot': me.preferred_time_slot
        } for me in module.module_elements]
        
        return jsonify({
            'module_id': module_id,
            'module_name': module.name,
            'module_code': module.code,
            'module_elements': module_elements_data
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _format_module(module):
    """Helper function to format module data"""
    return {
        'id': module.id,
        'code': module.code,
        'name': module.name,
        'description': module.description,
        'credits': module.credits,
        'major_id': module.major_id,
        'created_by_admin_id': module.created_by_admin_id,
        'created_at': module.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'updated_at': module.updated_at.strftime('%Y-%m-%d %H:%M:%S')
    }
