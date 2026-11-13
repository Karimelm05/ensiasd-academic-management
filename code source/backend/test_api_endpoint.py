"""Test the workload API endpoint directly"""
import requests
import json

# Test the workload summary endpoint
url = "http://localhost:5000/api/v1/professors/workload-summary"

try:
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ API Response successful!")
        print(f"✓ Total professors returned: {len(data)}")
        print(f"\n=== Sample Workload Data ===\n")
        
        for prof in data[:3]:
            print(f"Name: {prof['name']}")
            print(f"Type: {prof['professor_type']}")
            print(f"Current Hours: {prof['current_hours']}")
            print(f"Max Hours: {prof['max_hours']}")
            print(f"Utilization: {prof['utilization_percentage']}%")
            print(f"Overloaded: {prof['is_overloaded']}")
            print("-" * 50)
    else:
        print(f"✗ API Error: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"✗ Error: {str(e)}")
