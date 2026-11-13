"""
Test script for Phase 2: Professor Management
This script tests the basic functionality of professor management endpoints.
"""

import requests
import json

BASE_URL = "http://localhost:5000/api/v1"

def print_response(title, response):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)

def test_phase2():
    """Test Phase 2 endpoints"""
    
    print("\n🧪 TESTING PHASE 2: PROFESSOR MANAGEMENT")
    
    # Test 1: Get all professor types
    print("\n\n📋 TEST 1: Get All Professor Types")
    response = requests.get(f"{BASE_URL}/professor-types")
    print_response("GET /professor-types", response)
    
    # Test 2: Create a professor type (if needed)
    print("\n\n📋 TEST 2: Create Professor Type (Optional - may already exist)")
    new_type = {
        "name": "Professeur Chercheur",
        "max_hours": 15,
        "tp_hours_weight": 1.0,
        "cours_hours_weight": 1.0,
        "td_hours_weight": 1.5,
        "hourly_cost": 0.0,
        "is_vacataire": False,
        "description": "Research professor with 15 hours teaching load",
        "created_by_admin_id": 1
    }
    response = requests.post(f"{BASE_URL}/professor-types", json=new_type)
    print_response("POST /professor-types", response)
    
    # Test 3: Get specific professor type
    print("\n\n📋 TEST 3: Get Specific Professor Type")
    response = requests.get(f"{BASE_URL}/professor-types/1")
    print_response("GET /professor-types/1", response)
    
    # Test 4: Create a professor
    print("\n\n👨‍🏫 TEST 4: Create Professor")
    new_professor = {
        "first_name": "Ahmed",
        "last_name": "Benali",
        "email": "ahmed.benali@university.ma",
        "grade": "Professeur Assistant",
        "office": "Building B, Room 305",
        "hiring_date": "2023-09-01",
        "professor_type_id": 1,
        "created_by_admin_id": 1,
        "send_welcome_email": False
    }
    response = requests.post(f"{BASE_URL}/professors", json=new_professor)
    print_response("POST /professors", response)
    
    # Extract professor ID for further tests
    professor_id = None
    if response.status_code == 201:
        professor_id = response.json().get('professor', {}).get('id')
        print(f"\n✅ Created professor with ID: {professor_id}")
    
    # Test 5: Get all professors
    print("\n\n👨‍🏫 TEST 5: Get All Professors")
    response = requests.get(f"{BASE_URL}/professors")
    print_response("GET /professors", response)
    
    if professor_id:
        # Test 6: Get specific professor
        print(f"\n\n👨‍🏫 TEST 6: Get Specific Professor (ID: {professor_id})")
        response = requests.get(f"{BASE_URL}/professors/{professor_id}")
        print_response(f"GET /professors/{professor_id}", response)
        
        # Test 7: Create recurring weekly availability
        print(f"\n\n📅 TEST 7: Create Recurring Weekly Availability")
        availability = {
            "professor_id": professor_id,
            "day_of_week": "Monday",
            "start_time": "08:00",
            "end_time": "16:00",
            "is_available": True
        }
        response = requests.post(f"{BASE_URL}/availabilities", json=availability)
        print_response("POST /availabilities (weekly)", response)
        
        # Test 8: Create specific date unavailability
        print(f"\n\n📅 TEST 8: Create Specific Date Unavailability")
        unavailability = {
            "professor_id": professor_id,
            "specific_date": "2025-12-25",
            "is_available": False,
            "reason": "Christmas Holiday"
        }
        response = requests.post(f"{BASE_URL}/availabilities", json=unavailability)
        print_response("POST /availabilities (specific date)", response)
        
        # Test 9: Create date range unavailability
        print(f"\n\n📅 TEST 9: Create Date Range Unavailability")
        date_range = {
            "professor_id": professor_id,
            "start_date": "2025-12-20",
            "end_date": "2025-12-22",
            "is_available": False,
            "reason": "Conference"
        }
        response = requests.post(f"{BASE_URL}/availabilities", json=date_range)
        print_response("POST /availabilities (date range)", response)
        
        # Test 10: Get professor availabilities
        print(f"\n\n📅 TEST 10: Get Professor Availabilities")
        response = requests.get(f"{BASE_URL}/professors/{professor_id}/availabilities")
        print_response(f"GET /professors/{professor_id}/availabilities", response)
        
        # Test 11: Set weekly schedule
        print(f"\n\n📅 TEST 11: Set Complete Weekly Schedule")
        weekly_schedule = {
            "schedule": {
                "Monday": {"start_time": "08:00", "end_time": "16:00", "is_available": True},
                "Tuesday": {"start_time": "08:00", "end_time": "12:00", "is_available": True},
                "Wednesday": {"is_available": False, "reason": "Research day"},
                "Thursday": {"start_time": "14:00", "end_time": "18:00", "is_available": True},
                "Friday": {"start_time": "08:00", "end_time": "16:00", "is_available": True}
            }
        }
        response = requests.post(f"{BASE_URL}/professors/{professor_id}/weekly-schedule", json=weekly_schedule)
        print_response(f"POST /professors/{professor_id}/weekly-schedule", response)
        
        # Test 12: Get professor workload
        print(f"\n\n📊 TEST 12: Get Professor Workload")
        response = requests.get(f"{BASE_URL}/professors/{professor_id}/workload")
        print_response(f"GET /professors/{professor_id}/workload", response)
        
        # Test 13: Update professor
        print(f"\n\n👨‍🏫 TEST 13: Update Professor")
        update_data = {
            "grade": "Professeur Adjoint",
            "office": "Building A, Room 201"
        }
        response = requests.put(f"{BASE_URL}/professors/{professor_id}", json=update_data)
        print_response(f"PUT /professors/{professor_id}", response)
    
    print("\n\n" + "="*60)
    print("🎉 PHASE 2 TESTING COMPLETE!")
    print("="*60)
    print("\nNote: Make sure the server is running on http://localhost:5000")
    print("Run with: python test_phase2.py")


if __name__ == '__main__':
    try:
        test_phase2()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to server!")
        print("Please make sure the Flask server is running on http://localhost:5000")
        print("Start server with: python run.py")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
