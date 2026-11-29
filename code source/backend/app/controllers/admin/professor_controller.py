from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from werkzeug.security import generate_password_hash
from app import db
from app.utils.validators import ValidationError, validate_email, validate_positive_int
from app.models import Professor, User, ProfessorType
from app.utils.email_service import send_credentials_email
import secrets
import string


def generate_temporary_password(length=12):
    """
    Generate a secure temporary password
    """
    characters = (
        string.ascii_letters + string.digits + string.punctuation
    )
    password = ''.join(secrets.choice(characters) for _ in range(length))
    return password


def get_all_professors():
    """
    Get all professors with their details
    """
    try:
        professors = Professor.query.all()
        
        result = []
        for prof in professors:
            prof_type = prof.professor_type
            result.append(
                {
                    'id': prof.id,
                    'user_id': prof.user_id,
                    'name': prof.user.name if prof.user else None,
                    'email': prof.user.email if prof.user else None,
                    'grade': prof.grade,
                    'office': prof.office,
                    'hiring_date': (
                        prof.hiring_date.isoformat()
                        if prof.hiring_date
                        else None
                    ),
                    'total_hours_assigned': prof.total_hours_assigned,
                    'professor_type': (
                        {
                            'id': prof_type.id,
                            'name': prof_type.name,
                            'max_hours': prof_type.max_hours,
                            'is_vacataire': prof_type.is_vacataire,
                            'hourly_cost': prof_type.hourly_cost,
                        }
                        if prof_type
                        else None
                    ),
                    'created_at': (
                        prof.created_at.isoformat()
                        if prof.created_at else None
                    ),
                    'updated_at': (
                        prof.updated_at.isoformat() 
                        if prof.updated_at else None
                    ),
                }
            )
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_professor():
    """
    Create a new professor account
    Expected JSON payload:
    {
        "first_name": "Ahmed",
        "last_name": "Benali",
        "email": "a.benali@university.ma",
        "grade": "Professeur Assistant",
        "office": "Building B, Room 305",
        "hiring_date": "2023-09-01",
        "professor_type_id": 1,
        "created_by_admin_id": 1,
        "send_welcome_email": true  // Optional, default true
    }
    """
    try:
        data = parse_request_json()
        
        # Validate required fields. Accept either 'name' OR ('first_name' and 'last_name')
        if data.get('name'):
            # split name into first/last if possible
            parts = data['name'].strip().split(None, 1)
            first_name = parts[0]
            last_name = parts[1] if len(parts) > 1 else ''
            data['first_name'] = data.get('first_name', first_name)
            data['last_name'] = data.get('last_name', last_name)

        # Accept name field instead of first_name/last_name
        if not data.get('first_name') and not data.get('name'):
            return jsonify({'error': 'first_name or name is required'}), 400
        if not data.get('last_name') and not data.get('name'):
            return jsonify({'error': 'last_name or name is required'}), 400
        if not data.get('email'):
            return jsonify({'error': 'email is required'}), 400
        
        data['email'] = validate_email(data['email'])
        
        # If name provided but not first_name/last_name, split it
        if data.get('name') and (not data.get('first_name') or not data.get('last_name')):
            parts = data['name'].strip().split()
            data['first_name'] = parts[0]
            data['last_name'] = ' '.join(parts[1:]) if len(parts) > 1 else ''
        
        # If professor_type_id missing, use first professor type as default
        if not data.get('professor_type_id'):
            first_type = ProfessorType.query.first()
            if first_type:
                data['professor_type_id'] = first_type.id
            else:
                return jsonify({'error': 'No professor type exists; create one first'}), 400
        else:
            data['professor_type_id'] = validate_positive_int(data['professor_type_id'], 'professor_type_id')
        
        # Check if email already exists
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({'error': 'Email already exists'}), 400
        
        # Verify professor type exists
        professor_type = ProfessorType.query.get(data['professor_type_id'])
        if not professor_type:
            return jsonify({'error': 'Professor type not found'}), 404
        
        # Generate temporary password
        temp_password = generate_temporary_password()
        
        # Create User record
        full_name = f"{data['first_name']} {data['last_name']}"
        user = User(
            name=full_name,
            email=data['email'],
            password=generate_password_hash(temp_password),
            type='professor'
        )
        
        db.session.add(user)
        db.session.flush()  # Get user.id without committing
        
        # Create Professor record
        professor = Professor(
            user_id=user.id,
            grade=data.get('grade'),
            office=data.get('office'),
            hiring_date=data.get('hiring_date'),
            professor_type_id=data['professor_type_id'],
            total_hours_assigned=0.0,
            created_by_admin_id=data.get('created_by_admin_id')
        )
        
        db.session.add(professor)
        db.session.commit()
        
        # Send welcome email with credentials
        send_welcome_email = data.get('send_welcome_email', True)
        email_sent = False
        if send_welcome_email:
            email_sent = send_credentials_email(
                email=user.email,
                name=user.name,
                password=temp_password,
                role="professor"
            )
        
        notification = (
            'Welcome email sent successfully' 
            if email_sent else 
            ('Email not sent (send_welcome_email=false)' if not send_welcome_email else 'Failed to send welcome email')
        )

        prof_hiring_date = (
            professor.hiring_date.isoformat() 
            if professor.hiring_date else None
        )

        prof_type_data = None
        if professor_type:
            prof_type_data = {
                'id': professor_type.id,
                'name': professor_type.name,
                'max_hours': professor_type.max_hours,
            }

        return jsonify({
            'message': 'Professor created successfully',
            'professor': {
                'id': professor.id,
                'user_id': user.id,
                'name': user.name,
                'email': user.email,
                'grade': professor.grade,
                'office': professor.office,
                'hiring_date': prof_hiring_date,
                'professor_type': prof_type_data,
                'temporary_password': temp_password,
            },
            'notification': notification,
        }), 201
        
    except ValidationError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_professor_by_id(professor_id):
    """
    Get a specific professor by ID with full details
    """
    try:
        professor = Professor.query.get(professor_id)
        
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404
        
        prof_hiring_date = (
            professor.hiring_date.isoformat() 
            if professor.hiring_date else None
        )
        prof_created = (
            professor.created_at.isoformat() if professor.created_at else None
        )
        prof_updated = (
            professor.updated_at.isoformat() if professor.updated_at else None
        )

        prof_type = None
        if professor.professor_type:
            pt = professor.professor_type
            prof_type = {
                'id': pt.id,
                'name': pt.name,
                'max_hours': pt.max_hours,
                'tp_hours_weight': pt.tp_hours_weight,
                'cours_hours_weight': pt.cours_hours_weight,
                'td_hours_weight': pt.td_hours_weight,
                'hourly_cost': pt.hourly_cost,
                'is_vacataire': pt.is_vacataire,
            }

        return jsonify({
            'id': professor.id,
            'user_id': professor.user_id,
            'name': professor.user.name if professor.user else None,
            'email': professor.user.email if professor.user else None,
            'grade': professor.grade,
            'office': professor.office,
            'hiring_date': prof_hiring_date,
            'total_hours_assigned': professor.total_hours_assigned,
            'professor_type': prof_type,
            'availabilities_count': len(professor.availabilities),
            'assignments_count': len(professor.assignments),
            'created_at': prof_created,
            'updated_at': prof_updated,
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def update_professor(professor_id):
    """
    Update professor information
    """
    try:
        professor = Professor.query.get(professor_id)
        
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404
        
        data = parse_request_json()
        
        # Update User fields if provided
        if 'name' in data and professor.user:
            professor.user.name = data['name']
        if 'email' in data and professor.user:
            data['email'] = validate_email(data['email'])
            # Check if email is already taken by another user
            existing = User.query.filter_by(email=data['email']).first()
            if existing and existing.id != professor.user_id:
                return jsonify({'error': 'Email already exists'}), 400
            professor.user.email = data['email']
        
        # Update Professor fields
        if 'grade' in data:
            professor.grade = data['grade']
        if 'office' in data:
            professor.office = data['office']
        if 'hiring_date' in data:
            professor.hiring_date = data['hiring_date']
        if 'professor_type_id' in data:
            data['professor_type_id'] = validate_positive_int(data['professor_type_id'], 'professor_type_id')
            # Verify professor type exists
            professor_type = ProfessorType.query.get(data['professor_type_id'])
            if not professor_type:
                return jsonify({'error': 'Professor type not found'}), 404
            professor.professor_type_id = data['professor_type_id']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Professor updated successfully',
            'professor': {
                'id': professor.id,
                'name': professor.user.name if professor.user else None,
                'email': professor.user.email if professor.user else None,
                'grade': professor.grade,
                'office': professor.office,
                'hiring_date': professor.hiring_date.isoformat() 
                if professor.hiring_date else None,
                'professor_type': {
                    'id': professor.professor_type.id,
                    'name': professor.professor_type.name
                } if professor.professor_type else None
            }
        }), 200
        
    except ValidationError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_professor(professor_id):
    """
    Delete a professor
    """
    try:
        professor = Professor.query.get(professor_id)
        
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404
        
        # Delete user and professor records (cascade delete handles assignments)
        user = professor.user
        db.session.delete(professor)
        if user:
            db.session.delete(user)
        
        db.session.commit()
        
        return jsonify({'message': 'Professor deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_professor_workload(professor_id):
    """
    Get professor's workload summary including weighted hours
    """
    try:
        professor = Professor.query.get(professor_id)
        
        if not professor:
            return jsonify({'error': 'Professor not found'}), 404
        
        if not professor.professor_type:
            return jsonify({'error': 'Professor type not assigned'}), 400
        
        # Safely read professor type numeric fields, providing defaults
        pt = professor.professor_type
        cours_w = pt.cours_hours_weight or 1.0
        td_w = pt.td_hours_weight or 1.0
        tp_w = pt.tp_hours_weight or 1.0
        hourly_cost = pt.hourly_cost or 0.0

        # Calculate weighted hours from assignments
        total_weighted_hours = 0.0
        cours_hours = 0
        td_hours = 0
        tp_hours = 0
        
        for assignment in professor.assignments:
            if assignment.type == 'cours':
                hours = assignment.module_element.cours_hours or 0
                cours_hours += hours
                total_weighted_hours += (hours * cours_w)
            elif assignment.type == 'td':
                hours = assignment.module_element.td_hours or 0
                td_hours += hours
                total_weighted_hours += (hours * td_w)
            elif assignment.type == 'tp':
                hours = assignment.module_element.tp_hours or 0
                tp_hours += hours
                total_weighted_hours += (hours * tp_w)
        
        max_hours = professor.professor_type.max_hours or 0.0
        remaining_hours = max_hours - total_weighted_hours
        utilization_percentage = (
            (total_weighted_hours / max_hours * 100) if max_hours > 0 else 0
        )

        # Precompute weighted breakdown values to avoid long inline expressions
        cours_weighted = (cours_hours * cours_w)
        td_weighted = (td_hours * td_w)
        tp_weighted = (tp_hours * tp_w)
        total_actual_hours = cours_hours + td_hours + tp_hours
        
        # Calculate cost if vacataire
        total_cost = 0.0
        if professor.professor_type.is_vacataire:
            total_cost = (total_weighted_hours * hourly_cost)
        
        return jsonify({
            'professor_id': professor.id,
            'professor_name': professor.user.name if professor.user else None,
            'professor_type': professor.professor_type.name,
            'max_hours': max_hours,
            'breakdown': {
                'cours_hours': cours_hours,
                'cours_weighted': cours_weighted,
                'td_hours': td_hours,
                'td_weighted': td_weighted,
                'tp_hours': tp_hours,
                'tp_weighted': tp_weighted,
            },
            'total_actual_hours': total_actual_hours,
            'total_weighted_hours': total_weighted_hours,
            'remaining_hours': remaining_hours,
            'utilization_percentage': round(utilization_percentage, 2),
            'is_overloaded': total_weighted_hours > max_hours,
            'total_cost': total_cost 
            if professor.professor_type.is_vacataire else None,
            'assignments_count': len(professor.assignments),
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def get_workload_summary():
    """
    Get workload summary for all professors
    Returns a list of professors with their workload information
    """
    try:
        professors = Professor.query.all()
        
        result = []
        for professor in professors:
            if not professor.professor_type:
                continue
            
            # Safely read professor type numeric fields
            pt = professor.professor_type
            cours_w = pt.cours_hours_weight or 1.0
            td_w = pt.td_hours_weight or 1.0
            tp_w = pt.tp_hours_weight or 1.0
            
            # Calculate weighted hours from assignments
            total_weighted_hours = 0.0
            
            for assignment in professor.assignments:
                if assignment.type == 'cours':
                    hours = assignment.module_element.cours_hours or 0
                    total_weighted_hours += (hours * cours_w)
                elif assignment.type == 'td':
                    hours = assignment.module_element.td_hours or 0
                    total_weighted_hours += (hours * td_w)
                elif assignment.type == 'tp':
                    hours = assignment.module_element.tp_hours or 0
                    total_weighted_hours += (hours * tp_w)
            
            max_hours = professor.professor_type.max_hours or 0.0
            utilization_percentage = (
                (total_weighted_hours / max_hours * 100) if max_hours > 0 else 0
            )
            
            result.append({
                'id': professor.id,
                'name': professor.user.name if professor.user else None,
                'email': professor.user.email if professor.user else None,
                'professor_type': professor.professor_type.name,
                'max_hours': max_hours,
                'current_hours': round(total_weighted_hours, 2),
                'utilization_percentage': round(utilization_percentage, 2),
                'is_overloaded': total_weighted_hours > max_hours,
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500