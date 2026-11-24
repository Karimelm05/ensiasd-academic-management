from flask import jsonify, request
from app.utils.request_helpers import parse_request_json
from werkzeug.security import generate_password_hash
from app import db
from app.utils.validators import ValidationError, validate_email, validate_positive_int
from app.models import (
    Student,
    User,
    Major,
    ModuleElement,
    Enrollment,
    AcademicSession,
    Module
)
from app.utils.email_service import send_credentials_email
import secrets
import string
import csv
import io
from datetime import datetime


def generate_temporary_password(length=12):
    """
    Generate a secure temporary password
    """
    characters = (
        string.ascii_letters + string.digits + string.punctuation
    )
    password = ''.join(secrets.choice(characters) for _ in range(length))
    return password


def generate_student_number(major_id=None, year=None):
    """
    Auto-generate a unique student number
    Format: CS2025001 (Major Code + Year + Sequential Number)
    """
    if not year:
        year = datetime.now().year
    
    # Get major code (first 2 letters of major name)
    major_code = "ST"  # Default
    if major_id:
        major = Major.query.get(major_id)
        if major and major.name:
            # Extract first letters or use default
            words = major.name.split()
            if len(words) >= 2:
                major_code = (words[0][0] + words[1][0]).upper()
            else:
                major_code = major.name[:2].upper()
    
    # Find the latest student number for this year and major
    prefix = f"{major_code}{year}"
    latest_student = Student.query.filter(
        Student.student_number.like(f"{prefix}%")
    ).order_by(Student.student_number.desc()).first()
    
    if latest_student and latest_student.student_number:
        # Extract the sequential number and increment
        try:
            seq_num = int(latest_student.student_number[-3:]) + 1
        except ValueError:
            seq_num = 1
    else:
        seq_num = 1
    
    # Format: XXYYYY### (e.g., CS2025001)
    return f"{prefix}{seq_num:03d}"


def auto_enroll_student(student_id, major_id, academic_session_id):
    """
    Auto-enroll a student in all module elements for their major/semester
    """
    try:
        # Get all modules for the major
        modules = Module.query.filter_by(major_id=major_id).all()
        
        enrollments_created = []
        
        for module in modules:
            # Get all module elements for this module
            module_elements = ModuleElement.query.filter_by(
                module_id=module.id
            ).all()
            
            for module_element in module_elements:
                # Check if enrollment already exists
                existing_enrollment = Enrollment.query.filter_by(
                    student_id=student_id,
                    module_element_id=module_element.id,
                    academic_session_id=academic_session_id
                ).first()
                
                if not existing_enrollment:
                    # Create new enrollment
                    enrollment = Enrollment(
                        student_id=student_id,
                        module_element_id=module_element.id,
                        academic_session_id=academic_session_id,
                        status='active'
                    )
                    db.session.add(enrollment)
                    element_name = (
                        module_element.element.name
                        if module_element.element
                        else 'N/A'
                    )
                    enrollments_created.append({
                        'module': module.name,
                        'element': element_name,
                        'module_element_id': module_element.id
                    })
        
        db.session.commit()
        return enrollments_created
        
    except Exception as e:
        db.session.rollback()
        raise e


def send_welcome_email_legacy(email, name, temporary_password, student_number):
    """
    Legacy function - kept for backward compatibility
    Use send_credentials_email from email_service instead
    """
    return send_credentials_email(
        email=email,
        name=name,
        password=temporary_password,
        role="student"
    )


def get_all_students():
    """
    Get all students with their details
    """
    try:
        students = Student.query.all()
        
        result = []
        for student in students:
            major = student.major
            result.append({
                'id': student.id,
                'user_id': student.user_id,
                'name': student.user.name if student.user else None,
                'email': student.user.email if student.user else None,
                'student_number': student.student_number,
                'major': {
                    'id': major.id,
                    'name': major.name,
                    'semester': major.semester,
                    'academic_year': major.academic_year
                } if major else None,
                'enrollment_count': (
                    len(student.enrollments)
                    if student.enrollments
                    else 0
                ),
                'created_at': (
                    student.created_at.isoformat()
                    if student.created_at else None
                ),
                'updated_at': (
                    student.updated_at.isoformat()
                    if student.updated_at else None
                ),
            })
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def create_student():
    """
    Create a new student account (Single Creation)
    Expected JSON payload:
    {
        "first_name": "Fatima",
        "last_name": "El Amrani",
        "email": "f.elamrani@university.ma",
        "student_number": "CS2025001",  # Optional
        "major_id": 1,
        "created_by_admin_id": 1,
        "academic_session_id": 1,  # Optional
        "send_welcome_email": true,  # Optional, default true
        "auto_enroll": true  # Optional, default true
    }
    """
    try:
        data = parse_request_json()

        # Accept either first_name/last_name or single 'name'
        if not data.get('first_name') and not data.get('name'):
            return jsonify({'error': 'first_name or name is required'}), 400
        if not data.get('last_name') and not data.get('name'):
            return jsonify({'error': 'last_name or name is required'}), 400

        # If single name provided, split into first and last
        if data.get('name') and (not data.get('first_name') or not data.get('last_name')):
            parts = data['name'].strip().split()
            data['first_name'] = parts[0]
            data['last_name'] = ' '.join(parts[1:]) if len(parts) > 1 else ''
        
        # If major_id missing, use first major as default
        if not data.get('major_id'):
            first_major = Major.query.first()
            if first_major:
                data['major_id'] = first_major.id
            else:
                return jsonify({'error': 'No major exists; create one first'}), 400
        else:
            data['major_id'] = validate_positive_int(data['major_id'], 'major_id')
        
        # Generate email if missing
        if not data.get('email'):
            first = data.get('first_name', 'student').lower().replace(' ', '')
            last = data.get('last_name', '').lower().replace(' ', '')
            import time
            data['email'] = f"{first}.{last}{int(time.time() * 1000) % 10000}@university.edu"
        else:
            data['email'] = validate_email(data['email'])
        
        # Check if email already exists
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({'error': 'Email already exists'}), 400
        
        # Verify major exists
        major = Major.query.get(data['major_id'])
        if not major:
            return jsonify({'error': 'Major not found'}), 404
        
        # Generate temporary password
        temp_password = generate_temporary_password()
        hashed_password = generate_password_hash(temp_password)
        
        # Generate student number if not provided
        student_number = data.get('student_number')
        if not student_number:
            student_number = generate_student_number(
                major_id=data['major_id'],
                year=datetime.now().year
            )
        else:
            # Check if student number already exists
            existing_student = Student.query.filter_by(
                student_number=student_number
            ).first()
            if existing_student:
                return jsonify({
                    'error': 'Student number already exists'
                }), 400
        
        # Create User record
        full_name = f"{data.get('first_name','')} {data.get('last_name','')}".strip()
        new_user = User(
            name=full_name,
            email=data['email'],
            password=hashed_password,
            type='student'
        )
        db.session.add(new_user)
        db.session.flush()  # Get the user_id
        
        # Create Student record
        new_student = Student(
            user_id=new_user.id,
            student_number=student_number,
            major_id=data['major_id'],
            created_by_admin_id=data.get('created_by_admin_id')
        )
        db.session.add(new_student)
        db.session.flush()  # Get the student_id
        
        # Auto-enrollment process
        enrollments_created = []
        if data.get('auto_enroll', True):
            # Get or use active academic session
            academic_session_id = data.get('academic_session_id')
            if not academic_session_id:
                active_session = AcademicSession.query.filter_by(
                    is_active=True
                ).first()
                if active_session:
                    academic_session_id = active_session.id
            
            if academic_session_id:
                # Validate academic session exists
                try:
                    academic_session_id_int = int(academic_session_id)
                except (TypeError, ValueError):
                    db.session.rollback()
                    return jsonify(
                        {'error': 'Invalid academic_session_id'}), 400

                academic_session_obj = AcademicSession.query.get(
                    academic_session_id_int
                )
                if not academic_session_obj:
                    db.session.rollback()
                    return jsonify(
                        {'error': 'Academic session not found'}), 404

                enrollments_created = auto_enroll_student(
                    new_student.id,
                    data['major_id'],
                    academic_session_id_int
                )
        
        db.session.commit()
        
        # Send welcome email with credentials
        send_welcome = data.get('send_welcome_email', True)
        email_sent = False
        if send_welcome:
            email_sent = send_credentials_email(
                email=data['email'],
                name=full_name,
                password=temp_password,
                role="student"
            )
        
        email_info = {
            'status': 'sent' if email_sent else ('skipped' if not send_welcome else 'failed'),
            'recipient': data['email']
        }
        
        return jsonify({
            'message': 'Student created successfully',
            'student': {
                'id': new_student.id,
                'user_id': new_user.id,
                'name': full_name,
                'email': data['email'],
                'student_number': student_number,
                'major': {
                    'id': major.id,
                    'name': major.name,
                    'semester': major.semester
                },
                'temporary_password': temp_password,
                'enrollments_created': len(enrollments_created),
                'enrollment_details': enrollments_created
            },
            'email_sent': email_info is not None,
            'email_preview': email_info
        }), 201
        
    except ValidationError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def bulk_create_students():
    """
    Create multiple students from CSV upload
    Expected CSV format:
    first_name,last_name,email,student_number,major_id
    
    Or JSON payload:
    {
        "students": [
            {
                "first_name": "Fatima",
                "last_name": "El Amrani",
                "email": "f.elamrani@university.ma",
                "student_number": "CS2025001",
                "major_id": 1
            },
            ...
        ],
        "created_by_admin_id": 1,
        "academic_session_id": 1,
        "send_welcome_emails": true,
        "auto_enroll": true
    }
    """
    try:
        # Check if CSV file upload
        if 'file' in request.files:
            file = request.files['file']
            if not file.filename.endswith('.csv'):
                return jsonify({'error': 'Only CSV files are allowed'}), 400
            
            # Read CSV file
            stream = io.StringIO(
                file.stream.read().decode("UTF8"),
                newline=None
            )
            csv_reader = csv.DictReader(stream)
            students_data = list(csv_reader)
            
            # Get additional parameters from form data
            created_by_admin_id = request.form.get('created_by_admin_id')
            academic_session_id = request.form.get('academic_session_id')
            send_welcome_emails = (
                request.form.get('send_welcome_emails', 'true').lower()
                == 'true'
            )
            auto_enroll = (
                request.form.get('auto_enroll', 'true').lower()
                == 'true'
            )
        else:
            # JSON payload
            data = parse_request_json()
            students_data = data.get('students', [])
            # If no students array, create a sample student from top-level fields
            if not students_data and any(k in data for k in ['name', 'first_name', 'email']):
                students_data = [data]
            created_by_admin_id = data.get('created_by_admin_id')
            academic_session_id = data.get('academic_session_id')
            send_welcome_emails = data.get('send_welcome_emails', True)
            auto_enroll = data.get('auto_enroll', True)
        
        if not students_data:
            return jsonify({'error': 'No student data provided'}), 400
        
        # Get or use active academic session for auto-enrollment
        if auto_enroll and not academic_session_id:
            active_session = AcademicSession.query.filter_by(
                is_active=True
            ).first()
            if active_session:
                academic_session_id = active_session.id

        # If an academic_session_id was provided, validate it
        if academic_session_id:
            try:
                academic_session_id = int(academic_session_id)
            except (TypeError, ValueError):
                return jsonify({'error': 'Invalid academic_session_id'}), 400

            session_obj = AcademicSession.query.get(academic_session_id)
            if not session_obj:
                return jsonify({
                    'error': (
                        f'Academic session with id '
                        f'{academic_session_id} not found'
                    )
                }), 404
        
        created_students = []
        errors = []
        
        for idx, student_data in enumerate(students_data, start=1):
            try:
                # Accept either first_name/last_name or single 'name' per row
                if not student_data.get('first_name') and not student_data.get('name'):
                    errors.append({'row': idx, 'error': 'first_name or name is required'})
                    continue
                if not student_data.get('last_name') and not student_data.get('name'):
                    errors.append({'row': idx, 'error': 'last_name or name is required'})
                    continue
                if not student_data.get('email') or not student_data.get('major_id'):
                    errors.append({'row': idx, 'error': 'email and major_id are required'})
                    continue

                # If single name provided, split into first/last
                if student_data.get('name') and (not student_data.get('first_name') or not student_data.get('last_name')):
                    parts = student_data['name'].strip().split()
                    student_data['first_name'] = parts[0]
                    student_data['last_name'] = ' '.join(parts[1:]) if len(parts) > 1 else ''
                
                # Check if email already exists
                existing_user = User.query.filter_by(
                    email=student_data['email']
                ).first()
                if existing_user:
                    errors.append({
                        'row': idx,
                        'email': student_data['email'],
                        'error': 'Email already exists'
                    })
                    continue
                
                # Convert major_id to int
                try:
                    major_id = int(student_data['major_id'])
                except ValueError:
                    errors.append({
                        'row': idx,
                        'error': 'Invalid major_id'
                    })
                    continue
                
                # Verify major exists
                major = Major.query.get(major_id)
                if not major:
                    errors.append({
                        'row': idx,
                        'error': f'Major with id {major_id} not found'
                    })
                    continue
                
                # Generate temporary password
                temp_password = generate_temporary_password()
                hashed_password = generate_password_hash(temp_password)
                
                # Generate student number if not provided
                student_number = student_data.get('student_number')
                if not student_number:
                    student_number = generate_student_number(
                        major_id=major_id,
                        year=datetime.now().year
                    )
                else:
                    # Check if student number already exists
                    existing_student = Student.query.filter_by(
                        student_number=student_number
                    ).first()
                    if existing_student:
                        errors.append({
                            'row': idx,
                            'student_number': student_number,
                            'error': 'Student number already exists'
                        })
                        continue
                
                # Create User record
                full_name = (
                    f"{student_data['first_name']} "
                    f"{student_data['last_name']}"
                )
                new_user = User(
                    name=full_name,
                    email=student_data['email'],
                    password=hashed_password,
                    type='student'
                )
                db.session.add(new_user)
                db.session.flush()
                
                # Create Student record
                new_student = Student(
                    user_id=new_user.id,
                    student_number=student_number,
                    major_id=major_id,
                    created_by_admin_id=created_by_admin_id
                )
                db.session.add(new_student)
                db.session.flush()
                
                # Auto-enrollment
                enrollments_created = []
                if auto_enroll and academic_session_id:
                    enrollments_created = auto_enroll_student(
                        new_student.id,
                        major_id,
                        academic_session_id
                    )
                
                # Send welcome email
                email_info = None
                if send_welcome_emails:
                    email_info = send_welcome_email(
                        student_data['email'],
                        full_name,
                        temp_password,
                        student_number
                    )
                
                created_students.append({
                    'row': idx,
                    'id': new_student.id,
                    'name': full_name,
                    'email': student_data['email'],
                    'student_number': student_number,
                    'major': major.name,
                    'temporary_password': temp_password,
                    'enrollments_created': len(enrollments_created),
                    'email_sent': email_info is not None
                })
                
            except Exception as e:
                errors.append({
                    'row': idx,
                    'error': str(e)
                })
        
        # Commit all successful creations
        if created_students:
            db.session.commit()
        
        message = (
            f'Bulk import completed. {len(created_students)} '
            f'students created.'
        )
        return jsonify({
            'message': message,
            'created_students': created_students,
            'errors': errors,
            'summary': {
                'total_rows': len(students_data),
                'successful': len(created_students),
                'failed': len(errors)
            }
        }), 201 if created_students else 400
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_student_by_id(student_id):
    """
    Get a specific student by ID with full details including enrollments
    """
    try:
        student = Student.query.get(student_id)
        
        if not student:
            return jsonify({'error': 'Student not found'}), 404
        
        major = student.major
        
        # Get enrollment details
        enrollments = []
        for enrollment in student.enrollments:
            module_element = enrollment.module_element
            module = module_element.module if module_element else None
            element = module_element.element if module_element else None
            
            enrollments.append({
                'id': enrollment.id,
                'module': module.name if module else 'N/A',
                'element': element.name if element else 'N/A',
                'cours_hours': module_element.cours_hours
                if module_element else 0,
                'td_hours': module_element.td_hours if module_element else 0,
                'tp_hours': module_element.tp_hours if module_element else 0,
                'status': enrollment.status,
                'academic_session_id': enrollment.academic_session_id
            })
        
        return jsonify({
            'id': student.id,
            'user_id': student.user_id,
            'name': student.user.name if student.user else None,
            'email': student.user.email if student.user else None,
            'student_number': student.student_number,
            'major': {
                'id': major.id,
                'name': major.name,
                'semester': major.semester,
                'academic_year': major.academic_year,
                'description': major.description
            } if major else None,
            'enrollments': enrollments,
            'created_at': (
                student.created_at.isoformat()
                if student.created_at else None
            ),
            'updated_at': (
                student.updated_at.isoformat() 
                if student.updated_at else None
            ),
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def update_student(student_id):
    """
    Update a student's information
    """
    try:
        student = Student.query.get(student_id)
        
        if not student:
            return jsonify({'error': 'Student not found'}), 404
        
        data = parse_request_json()
        
        # Update user information if provided (also accept single 'name')
        if 'name' in data:
            parts = data['name'].strip().split()
            if len(parts) == 1:
                student.user.name = parts[0]
            else:
                student.user.name = f"{parts[0]} {' '.join(parts[1:])}"
        elif 'first_name' in data or 'last_name' in data:
            user = student.user
            if 'first_name' in data and 'last_name' in data:
                user.name = f"{data['first_name']} {data['last_name']}"
            elif 'first_name' in data:
                parts = user.name.split()
                user.name = f"{data['first_name']} {parts[-1] if len(parts) > 1 else ''}"
            elif 'last_name' in data:
                parts = user.name.split()
                user.name = f"{parts[0]} {data['last_name']}"
        
        if 'email' in data:
            data['email'] = validate_email(data['email'])
            # Check if new email already exists
            existing = User.query.filter_by(email=data['email']).first()
            if existing and existing.id != student.user_id:
                return jsonify({'error': 'Email already exists'}), 400
            student.user.email = data['email']
        
        # Update student information
        if 'student_number' in data:
            # Check if new student number already exists
            existing = Student.query.filter_by(
                student_number=data['student_number']
            ).first()
            if existing and existing.id != student_id:
                return jsonify({'error': 'Student number already exists'}), 400
            student.student_number = data['student_number']
        
        if 'major_id' in data:
            data['major_id'] = validate_positive_int(data['major_id'], 'major_id')
            # Verify new major exists
            major = Major.query.get(data['major_id'])
            if not major:
                return jsonify({'error': 'Major not found'}), 404
            
            # Update major
            student.major_id = data['major_id']
            
            # Re-enroll if requested
            if data.get('re_enroll', False):
                # Get active academic session
                active_session = AcademicSession.query.filter_by(
                    is_active=True
                ).first()
                
                if active_session:
                    # Remove old enrollments for the current session
                    Enrollment.query.filter_by(
                        student_id=student_id,
                        academic_session_id=active_session.id
                    ).delete()
                    
                    # Create new enrollments for new major
                    auto_enroll_student(
                        student_id,
                        data['major_id'],
                        active_session.id
                    )
        
        db.session.commit()
        
        return jsonify({
            'message': 'Student updated successfully',
            'student': {
                'id': student.id,
                'name': student.user.name,
                'email': student.user.email,
                'student_number': student.student_number,
                'major_id': student.major_id
            }
        }), 200
        
    except ValidationError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def delete_student(student_id):
    """
    Delete a student account
    """
    try:
        student = Student.query.get(student_id)
        
        if not student:
            return jsonify({'error': 'Student not found'}), 404
        
        # Store user_id before deleting student
        user_id = student.user_id
        
        # Delete student record (cascade delete handles enrollments)
        db.session.delete(student)
        
        # Delete user record (cascade delete handles notifications)
        user = User.query.get(user_id)
        if user:
            db.session.delete(user)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Student deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


def get_students_by_major(major_id):
    """
    Get all students enrolled in a specific major
    """
    try:
        major = Major.query.get(major_id)
        
        if not major:
            return jsonify({'error': 'Major not found'}), 404
        
        students = Student.query.filter_by(major_id=major_id).all()
        
        result = []
        for student in students:
            result.append({
                'id': student.id,
                'name': student.user.name if student.user else None,
                'email': student.user.email if student.user else None,
                'student_number': student.student_number,
                'enrollment_count': len(student.enrollments)
                if student.enrollments else 0
            })
        
        return jsonify({
            'major': {
                'id': major.id,
                'name': major.name,
                'semester': major.semester
            },
            'total_students': len(result),
            'students': result
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
