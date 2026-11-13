from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from app.models import Major, Admin, Professor, db


def create_major():
    """
    Create a new major (program)
    Admin → Majors → Create New
    """
    try:
        data = parse_request_json()

        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400

        # Validate required fields
        if 'name' not in data:
            return jsonify({'error': 'name is required'}), 400

        # Resolve admin: allow missing admin_id (use first admin)
        if 'admin_id' not in data:
            admin = Admin.query.first()
            if admin:
                data['admin_id'] = admin.id
        else:
            admin = Admin.query.get(data['admin_id'])
        if not admin:
            return jsonify({'error': 'Admin not found'}), 404
        
        # Verify responsible professor if provided
        responsible_professor_id = data.get('responsible_professor_id')
        if responsible_professor_id:
            professor = Professor.query.get(responsible_professor_id)
            if not professor:
                return jsonify({'error': 'Professor not found'}), 404
        
        # Create major
        major = Major(
            name=data['name'],
            description=data.get('description'),
            academic_year=data.get('academic_year'),
            semester=data.get('semester'),
            responsible_professor_id=responsible_professor_id,
            created_by_admin_id=data['admin_id']
        )
        
        db.session.add(major)
        db.session.commit()

        return (
            jsonify({
                'message': 'Major created successfully',
                'major': _format_major(major),
            }),
            201,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_all_majors():
    """Get all majors"""
    try:
        majors = Major.query.all()
        majors_data = []
        for major in majors:
            majors_data.append(_format_major(major))

        return jsonify(majors_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_major_by_id(major_id):
    """Get major by ID with detailed information"""
    try:
        major = Major.query.get(major_id)
        if not major:
            return jsonify({'error': 'Major not found'}), 404
        
        # Get detailed info
        major_data = _format_major(major)

        # Add responsible professor details
        if major.responsible_professor_id:
            professor = Professor.query.get(
                major.responsible_professor_id
            )
            if professor:
                major_data['responsible_professor'] = {
                    'id': professor.id,
                    'name': professor.user.name,
                    'email': professor.user.email,
                    'grade': professor.grade,
                }

        # Add module and student counts
        major_data['total_modules'] = len(major.modules)
        major_data['total_students'] = len(major.students)

        return jsonify(major_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def update_major(major_id):
    """Update an existing major"""
    try:
        major = Major.query.get(major_id)
        if not major:
            return jsonify({'error': 'Major not found'}), 404
        
        data = parse_request_json()
        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400
        
        # Update fields if provided
        if 'name' in data:
            major.name = data['name']
        if 'description' in data:
            major.description = data['description']
        if 'academic_year' in data:
            major.academic_year = data['academic_year']
        if 'semester' in data:
            major.semester = data['semester']
        if 'responsible_professor_id' in data:
            if data['responsible_professor_id']:
                professor = Professor.query.get(
                    data['responsible_professor_id']
                )
                if not professor:
                    return jsonify({'error': 'Professor not found'}), 404
            major.responsible_professor_id = data['responsible_professor_id']
        
        db.session.commit()

        return (
            jsonify({
                'message': 'Major updated successfully',
                'major': _format_major(major),
            }),
            200,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_major(major_id):
    """Delete a major"""
    try:
        major = Major.query.get(major_id)
        if not major:
            return jsonify({'error': 'Major not found'}), 404
        
        db.session.delete(major)
        db.session.commit()

        return (
            jsonify({'message': 'Major deleted successfully'}),
            200,
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_majors_by_academic_year(academic_year):
    """Get all majors for a specific academic year"""
    try:
        majors = Major.query.filter_by(academic_year=academic_year).all()
        majors_data = []
        for major in majors:
            majors_data.append(_format_major(major))

        return jsonify(majors_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def get_major_modules(major_id):
    """Get all modules for a specific major"""
    try:
        major = Major.query.get(major_id)
        if not major:
            return jsonify({'error': 'Major not found'}), 404
        
        modules_data = []
        for module in major.modules:
            modules_data.append({
                'id': module.id,
                'code': module.code,
                'name': module.name,
                'description': module.description,
                'credits': module.credits,
            })

        return (
            jsonify({
                'major_id': major_id,
                'major_name': major.name,
                'modules': modules_data,
            }),
            200,
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _format_major(major):
    """Helper function to format major data"""
    return {
        'id': major.id,
        'name': major.name,
        'description': major.description,
        'academic_year': major.academic_year,
        'semester': major.semester,
        'responsible_professor_id': major.responsible_professor_id,
        'created_by_admin_id': major.created_by_admin_id,
        'created_at': major.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'updated_at': major.updated_at.strftime('%Y-%m-%d %H:%M:%S')
    }
