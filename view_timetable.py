import sqlite3

conn = sqlite3.connect("timetable.db")
cursor = conn.cursor()

cursor.execute("""
SELECT 
    c.class_name,
    d.day_name,
    ts.start_time,
    ts.end_time,
    s.subject_name,
    t.name
FROM timetable tt
JOIN classes c ON tt.class_id = c.class_id
JOIN days d ON tt.day_id = d.day_id
JOIN time_slots ts ON tt.slot_id = ts.slot_id
JOIN subjects s ON tt.subject_id = s.subject_id
JOIN teachers t ON tt.teacher_id = t.teacher_id
ORDER BY c.class_name, d.day_id, ts.start_time
""")

rows = cursor.fetchall()

current_class = None
current_day = None

for row in rows:
    class_name, day, start, end, subject, teacher = row

    if class_name != current_class:
        print(f"\n📘 CLASS: {class_name}")
        current_class = class_name
        current_day = None

    if day != current_day:
        print(f"\n  {day}")
        current_day = day

    print(f"    {start}-{end} → {subject} ({teacher})")

conn.close()
