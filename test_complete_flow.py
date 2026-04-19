import requests

# Test the complete flow
print("Testing API endpoints...")

# 1. Test classes
classes_response = requests.get('http://localhost:5000/api/classes')
print(f"Classes Status: {classes_response.status_code}")
classes = classes_response.json()
print(f"Classes: {classes}")

if classes and len(classes) > 0:
    first_class = classes[0]['name']
    print(f"First class name: '{first_class}'")
    
    # 2. Test timetable with exact class name
    timetable_response = requests.get(f'http://localhost:5000/api/timetable/{first_class}')
    print(f"Timetable Status: {timetable_response.status_code}")
    timetable = timetable_response.json()
    print(f"Timetable days: {list(timetable.keys())}")
    print(f"First day slots: {list(timetable.get(list(timetable.keys())[0], {}).keys())}")
    
    # 3. Count assigned periods
    assigned_count = 0
    for day, slots in timetable.items():
        for slot, content in slots.items():
            if content and content.strip():
                assigned_count += 1
    print(f"Total assigned periods: {assigned_count}")
else:
    print("No classes found")
