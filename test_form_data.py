import requests
import json

# Test case that should work - 2 subjects, reasonable time
test_data = {
    "subject_class_map": [
        {"class_name": "Class A", "subject_name": "Math", "periods_per_week": 2},
        {"class_name": "Class A", "subject_name": "Science", "periods_per_week": 2}
    ],
    "teacher_subject": [
        {"teacher_name": "Teacher1", "subject_name": "Math", "login_time": "09:00", "logout_time": "17:00"},
        {"teacher_name": "Teacher2", "subject_name": "Science", "login_time": "09:00", "logout_time": "17:00"}
    ],
    "days_config": [
        {"day_name": "Monday", "start_time": "09:00", "end_time": "13:00"},
        {"day_name": "Tuesday", "start_time": "09:00", "end_time": "13:00"},
        {"day_name": "Wednesday", "start_time": "09:00", "end_time": "13:00"},
        {"day_name": "Thursday", "start_time": "09:00", "end_time": "13:00"},
        {"day_name": "Friday", "start_time": "09:00", "end_time": "13:00"}
    ]
}

print("Testing with moderate data...")
print(f"Total periods needed: 4 (2 Math + 2 Science)")
print(f"Total time slots available: 5 days × 6 slots = 30 slots")

try:
    response = requests.post('http://localhost:5000/api/generate-from-form', 
                           json=test_data,
                           headers={'Content-Type': 'application/json'})
    
    print(f"\nStatus Code: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    
    if response.status_code == 200:
        # Test timetable retrieval
        timetable_response = requests.get('http://localhost:5000/api/timetable/Class%20A')
        print(f"\nTimetable Status: {timetable_response.status_code}")
        timetable = timetable_response.json()
        
        # Count assigned periods
        assigned_count = 0
        for day, slots in timetable.items():
            for slot, content in slots.items():
                if content and content != "BREAK":
                    assigned_count += 1
        print(f"Total assigned periods: {assigned_count}")
        
    else:
        print("\nTroubleshooting tips:")
        print("1. Try reducing periods_per_week values")
        print("2. Try increasing college hours (end_time)")
        print("3. Try adding more days")
        print("4. Ensure teacher availability covers college hours")
    
except Exception as e:
    print(f"Error: {e}")
