import requests
import json

# 1. Submit form data (simulate frontend form)
test_data = {
    "subject_class_map": [
        {"class_name": "BCA 1", "subject_name": "Math", "periods_per_week": 2},
        {"class_name": "BCA 1", "subject_name": "Science", "periods_per_week": 2}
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

print("🔄 STEP 1: Submitting form data...")
form_response = requests.post('http://localhost:5000/api/generate-from-form', 
                             json=test_data,
                             headers={'Content-Type': 'application/json'})

print(f"Form submission status: {form_response.status_code}")
form_result = form_response.json()
print(f"Form result: {form_result}")

if form_response.status_code == 200:
    print("✅ Form submission successful!")
    
    print("\n🔄 STEP 2: Fetching classes...")
    classes_response = requests.get('http://localhost:5000/api/classes')
    print(f"Classes status: {classes_response.status_code}")
    classes = classes_response.json()
    print(f"Classes: {classes}")
    
    if classes and len(classes) > 0:
        first_class = classes[0]['name']
        print(f"\n🔄 STEP 3: Fetching timetable for class: '{first_class}'")
        
        # Test with exact class name from API
        timetable_response = requests.get(f'http://localhost:5000/api/timetable/{first_class}')
        print(f"Timetable status: {timetable_response.status_code}")
        
        if timetable_response.status_code == 200:
            timetable = timetable_response.json()
            print(f"✅ Timetable fetched successfully!")
            print(f"Days: {list(timetable.keys())}")
            
            # Count assignments
            total_assigned = 0
            for day, slots in timetable.items():
                for slot, content in slots.items():
                    if content and content.strip():
                        total_assigned += 1
            print(f"Total assigned periods: {total_assigned}")
        else:
            print(f"❌ Timetable fetch failed: {timetable_response.status_code}")
    else:
        print("❌ No classes found")
else:
    print(f"❌ Form submission failed: {form_result}")
