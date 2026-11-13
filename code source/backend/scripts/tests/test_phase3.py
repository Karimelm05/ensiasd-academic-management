"""
Test file for Phase 3: Student Management

This script tests all student management functionality including:
- Single student creation with auto-enrollment
- Bulk student import via JSON
- Student retrieval and filtering
- Student updates
- Auto-enrollment process
"""

import requests
import json
from datetime import datetime

# API Base URL
BASE_URL = 'http://localhost:5000/api/v1'

# Test Data
ADMIN_ID = 1  # Adjust based on your admin ID
MAJOR_ID = 1  # Adjust based on your major ID
ACADEMIC_SESSION_ID = 1  # Adjust based on your academic session ID


def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'=' * 80}")
    print(f"{title:^80}")
    print(f"{'=' * 80}\n")


def print_response(response, title="Response"):
    """Pretty print API response"""
    print(f"\n{title}:")
    print(f"Status Code: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except Exception:
        print(response.text)
    print("-" * 80)


def test_create_single_student():
    """Test creating a single student with auto-enrollment"""
    print_section("TEST 1: Create Single Student")
    
    student_data = {
        "first_name": "Fatima",
        "last_name": "El Amrani",
        "email": "f.elamrani@university.ma",
        "major_id": MAJOR_ID,
        "created_by_admin_id": ADMIN_ID,
        "academic_session_id": ACADEMIC_SESSION_ID,
        "send_welcome_email": True,
        "auto_enroll": True
    }
    
    student_name = (f"{student_data['first_name']} "
                    f"{student_data['last_name']}")
    print(f"Creating student: {student_name}")
    response = requests.post(f'{BASE_URL}/students', json=student_data)
    print_response(response, "Student Creation Response")
    
    if response.status_code == 201:
        student = response.json().get('student', {})
        print("\n✓ Student created successfully!")
        print(f"  - ID: {student.get('id')}")
        print(f"  - Name: {student.get('name')}")
        print(f"  - Student Number: {student.get('student_number')}")
        print(f"  - Temporary Password: {student.get('temporary_password')}")
        print(f"  - Enrollments Created: {student.get('enrollments_created')}")
        return student.get('id')
    else:
        print("✗ Failed to create student")
        return None


def test_create_student_with_custom_number():
    """Test creating a student with a custom student number"""
    print_section("TEST 2: Create Student with Custom Student Number")
    
    student_data = {
        "first_name": "Ahmed",
        "last_name": "Bennani",
        "email": "a.bennani@university.ma",
        "student_number": "CS2025999",  # Custom number
        "major_id": MAJOR_ID,
        "created_by_admin_id": ADMIN_ID,
        "auto_enroll": True
    }
    
    response = requests.post(f'{BASE_URL}/students', json=student_data)
    print_response(response, "Student Creation with Custom Number")
    
    if response.status_code == 201:
        print("✓ Student created with custom number successfully!")
        return response.json().get('student', {}).get('id')
    else:
        print("✗ Failed to create student")
        return None


def test_bulk_create_students():
    """Test bulk student creation via JSON"""
    print_section("TEST 3: Bulk Create Students")
    
    bulk_data = {
        "students": [
            {
                "first_name": "Sara",
                "last_name": "Alaoui",
                "email": "s.alaoui@university.ma",
                "major_id": MAJOR_ID
            },
            {
                "first_name": "Mohamed",
                "last_name": "Idrissi",
                "email": "m.idrissi@university.ma",
                "major_id": MAJOR_ID
            },
            {
                "first_name": "Zineb",
                "last_name": "Tazi",
                "email": "z.tazi@university.ma",
                "major_id": MAJOR_ID
            }
        ],
        "created_by_admin_id": ADMIN_ID,
        "academic_session_id": ACADEMIC_SESSION_ID,
        "send_welcome_emails": True,
        "auto_enroll": True
    }
    
    print(f"Creating {len(bulk_data['students'])} students in bulk...")
    response = requests.post(f'{BASE_URL}/students/bulk', json=bulk_data)
    print_response(response, "Bulk Student Creation Response")
    
    if response.status_code == 201:
        summary = response.json().get('summary', {})
        print("\n✓ Bulk creation completed!")
        print(f"  - Total Rows: {summary.get('total_rows')}")
        print(f"  - Successful: {summary.get('successful')}")
        print(f"  - Failed: {summary.get('failed')}")
    else:
        print("✗ Bulk creation failed")


def test_get_all_students():
    """Test retrieving all students"""
    print_section("TEST 4: Get All Students")
    
    response = requests.get(f'{BASE_URL}/students')
    print_response(response, "All Students")
    
    if response.status_code == 200:
        students = response.json()
        print(f"\n✓ Retrieved {len(students)} students")
        for student in students[:5]:  # Show first 5
            enrollment_count = student.get('enrollment_count', 0)
            print(f"  - {student['name']} ({student['student_number']}) "
                  f"- {enrollment_count} enrollments")
    else:
        print("✗ Failed to retrieve students")


def test_get_student_by_id(student_id):
    """Test retrieving a specific student with full details"""
    print_section(f"TEST 5: Get Student by ID ({student_id})")
    
    if not student_id:
        print("⚠ Skipping test - no student ID available")
        return
    
    response = requests.get(f'{BASE_URL}/students/{student_id}')
    print_response(response, f"Student Details (ID: {student_id})")
    
    if response.status_code == 200:
        student = response.json()
        print("\n✓ Student Details Retrieved:")
        print(f"  - Name: {student.get('name')}")
        print(f"  - Email: {student.get('email')}")
        print(f"  - Student Number: {student.get('student_number')}")
        print(f"  - Major: {student.get('major', {}).get('name')}")
        print(f"  - Total Enrollments: {len(student.get('enrollments', []))}")
        
        if student.get('enrollments'):
            print("\n  Enrolled Courses:")
            for enrollment in student['enrollments'][:5]:  # Show first 5
                module = enrollment.get('module')
                element = enrollment.get('element')
                status = enrollment.get('status')
                print(f"    • {module} - {element} ({status})")
    else:
        print("✗ Failed to retrieve student")


def test_get_students_by_major():
    """Test retrieving students by major"""
    print_section(f"TEST 6: Get Students by Major (Major ID: {MAJOR_ID})")
    
    response = requests.get(f'{BASE_URL}/students/major/{MAJOR_ID}')
    print_response(response, "Students by Major")
    
    if response.status_code == 200:
        data = response.json()
        major_name = data.get('major', {}).get('name')
        print(f"\n✓ Retrieved students for major: {major_name}")
        print(f"  - Total Students: {data.get('total_students')}")
        
        for student in data.get('students', [])[:5]:  # Show first 5
            print(f"  - {student['name']} ({student['student_number']})")
    else:
        print("✗ Failed to retrieve students by major")


def test_update_student(student_id):
    """Test updating student information"""
    print_section(f"TEST 7: Update Student (ID: {student_id})")
    
    if not student_id:
        print("⚠ Skipping test - no student ID available")
        return
    
    update_data = {
        "first_name": "Fatima",
        "last_name": "El Amrani-Updated",
        "email": "f.elamrani.updated@university.ma"
    }
    
    print(f"Updating student {student_id}...")
    response = requests.put(
        f'{BASE_URL}/students/{student_id}',
        json=update_data
    )
    print_response(response, "Student Update Response")
    
    if response.status_code == 200:
        print("✓ Student updated successfully!")
    else:
        print("✗ Failed to update student")


def test_error_handling():
    """Test error handling with invalid data"""
    print_section("TEST 8: Error Handling")
    
    # Test 1: Missing required fields
    print("\n8.1: Testing missing required fields...")
    invalid_data = {
        "first_name": "Test",
        # Missing last_name, email, major_id
    }
    response = requests.post(f'{BASE_URL}/students', json=invalid_data)
    error_msg = response.json().get('error', '')
    print(f"Status: {response.status_code} - {error_msg}")
    
    # Test 2: Duplicate email
    print("\n8.2: Testing duplicate email...")
    duplicate_data = {
        "first_name": "Test",
        "last_name": "User",
        "email": "f.elamrani@university.ma",  # Already exists from test 1
        "major_id": MAJOR_ID
    }
    response = requests.post(f'{BASE_URL}/students', json=duplicate_data)
    error_msg = response.json().get('error', '')
    print(f"Status: {response.status_code} - {error_msg}")
    
    # Test 3: Invalid major ID
    print("\n8.3: Testing invalid major ID...")
    invalid_major_data = {
        "first_name": "Test",
        "last_name": "User",
        "email": "test@university.ma",
        "major_id": 99999  # Non-existent major
    }
    response = requests.post(f'{BASE_URL}/students', json=invalid_major_data)
    error_msg = response.json().get('error', '')
    print(f"Status: {response.status_code} - {error_msg}")
    
    # Test 4: Non-existent student
    print("\n8.4: Testing retrieval of non-existent student...")
    response = requests.get(f'{BASE_URL}/students/99999')
    error_msg = response.json().get('error', '')
    print(f"Status: {response.status_code} - {error_msg}")
    
    print("\n✓ Error handling tests completed")


def test_auto_enrollment_verification(student_id):
    """Verify that auto-enrollment created the correct enrollments"""
    print_section(f"TEST 9: Verify Auto-Enrollment (Student ID: {student_id})")
    
    if not student_id:
        print("⚠ Skipping test - no student ID available")
        return
    
    # Get student details
    response = requests.get(f'{BASE_URL}/students/{student_id}')
    
    if response.status_code == 200:
        student = response.json()
        enrollments = student.get('enrollments', [])
        
        print(f"Student: {student.get('name')}")
        print(f"Major: {student.get('major', {}).get('name')}")
        print(f"Total Enrollments: {len(enrollments)}")
        
        if enrollments:
            print("\n✓ Auto-enrollment successful!")
            print(f"  Enrolled in {len(enrollments)} module elements:")
            
            # Group by module
            modules = {}
            for enrollment in enrollments:
                module = enrollment.get('module')
                if module not in modules:
                    modules[module] = []
                modules[module].append(enrollment)
            
            for module, elements in modules.items():
                print(f"\n  {module}:")
                for element in elements:
                    hours = f"Cours: {element.get('cours_hours', 0)}h, " \
                           f"TD: {element.get('td_hours', 0)}h, " \
                           f"TP: {element.get('tp_hours', 0)}h"
                    print(f"    • {element.get('element')} ({hours})")
        else:
            print("⚠ No enrollments found for this student")
    else:
        print("✗ Failed to retrieve student for enrollment verification")


def run_all_tests():
    """Run all Phase 3 tests"""
    print("\n" + "=" * 80)
    print("PHASE 3: STUDENT MANAGEMENT - TEST SUITE".center(80))
    print("=" * 80)
    print("\nTest Configuration:")
    print(f"  - Base URL: {BASE_URL}")
    print(f"  - Admin ID: {ADMIN_ID}")
    print(f"  - Major ID: {MAJOR_ID}")
    print(f"  - Academic Session ID: {ACADEMIC_SESSION_ID}")
    start_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"  - Test Start Time: {start_time}")
    
    try:
        # Run tests in sequence
        student_id = test_create_single_student()
        test_create_student_with_custom_number()
        test_bulk_create_students()
        test_get_all_students()
        test_get_student_by_id(student_id)
        test_get_students_by_major()
        test_update_student(student_id)
        test_error_handling()
        test_auto_enrollment_verification(student_id)
        
        print_section("TEST SUITE COMPLETED")
        print("✓ All Phase 3 tests have been executed")
        end_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"✓ Test End Time: {end_time}")
        
    except requests.exceptions.ConnectionError:
        print("\n✗ ERROR: Could not connect to the API server")
        print(f"  Please ensure the Flask server is running at {BASE_URL}")
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")


if __name__ == '__main__':
    run_all_tests()
