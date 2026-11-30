from flask import jsonify
from app.utils.request_helpers import parse_request_json
from werkzeug.security import check_password_hash
from app.models import User, Admin, Professor, Student
from app.utils.auth import create_token

def login():
    """
    Unified login endpoint for all user types.
    """
    try:
        data = parse_request_json()
        email = data.get('email') or data.get('username')
        password = data.get('password')
        role = data.get('role') # Optional

        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Find user by email
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Check password
        if not check_password_hash(user.password, password):
            return jsonify({'error': 'Invalid credentials'}), 401
            
        # If role is specified, verify it matches
        if role and user.type != role:
            return jsonify({'error': f'User is not a {role}'}), 403

        # Prepare response
        response_data = {
            'message': 'Login successful',
            'token': create_token(user),
            'role': user.type,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'type': user.type
            }
        }
        
        # Add role-specific details
        if user.type == 'admin':
            admin = Admin.query.filter_by(user_id=user.id).first()
            if admin:
                response_data['admin'] = {
                    'id': admin.id,
                    'user_id': user.id,
                    'name': user.name,
                    'email': user.email,
                    'department': admin.department,
                    'permissions': admin.permissions
                }
        elif user.type == 'professor':
            professor = Professor.query.filter_by(user_id=user.id).first()
            if professor:
                 response_data['professor'] = {
                    'id': professor.id,
                    'user_id': user.id,
                    'name': user.name,
                    'email': user.email,
                    'grade': professor.grade,
                    'office': professor.office
                }
        elif user.type == 'student':
            student = Student.query.filter_by(user_id=user.id).first()
            if student:
                 response_data['student'] = {
                    'id': student.id,
                    'user_id': user.id,
                    'name': user.name,
                    'email': user.email,
                    'student_number': student.student_number,
                    'major_id': student.major_id
                }

        return jsonify(response_data), 200

    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

def logout():
    """
    Logout endpoint.
    """
    return jsonify({'message': 'Logged out successfully'}), 200
