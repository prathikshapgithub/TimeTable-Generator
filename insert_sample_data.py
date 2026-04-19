import sqlite3

def insert_sample_data():
    """Robust dataset insertion with dynamic ID fetching"""
    conn = sqlite3.connect("timetable.db")
    cursor = conn.cursor()
    
    print("🔄 Creating clean dataset...")
    
    # Clear existing data
    cursor.execute("DELETE FROM timetable")
    cursor.execute("DELETE FROM class_subjects")
    cursor.execute("DELETE FROM teacher_subjects")
    cursor.execute("DELETE FROM classes")
    cursor.execute("DELETE FROM subjects")
    cursor.execute("DELETE FROM teachers")
    cursor.execute("DELETE FROM days")
    cursor.execute("DELETE FROM time_slots")
    
    # ---------- DAYS ----------
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    for day in days:
        cursor.execute("INSERT INTO days (day_name) VALUES (?)", (day,))
    
    # ---------- TIME SLOTS ----------
    time_slots = [
        ("09:00", "10:00", 0),
        ("10:00", "11:00", 0),
        ("11:00", "12:00", 0),
        ("12:00", "13:00", 1),  # BREAK
        ("13:00", "14:00", 0),
        ("14:00", "15:00", 0)
    ]
    
    for slot in time_slots:
        cursor.execute("""
            INSERT INTO time_slots (start_time, end_time, is_break)
            VALUES (?, ?, ?)
        """, slot)
    
    # ---------- TEACHERS ----------
    teachers = [
        ("Alice", "09:00", "15:00"),   # Math
        ("Bob", "09:00", "15:00"),     # Physics
        ("Carol", "09:00", "15:00"),   # Chemistry
        ("David", "09:00", "15:00"),   # Biology
        ("Eve", "09:00", "15:00"),     # Computer Science
        ("Frank", "09:00", "15:00"),   # Data Structures
        ("Grace", "09:00", "15:00"),   # Operating Systems
        ("Henry", "09:00", "14:00"),   # Software Engineering
        ("Ivy", "09:00", "15:00"),     # Math (backup)
        ("Jack", "09:00", "15:00"),    # Physics (backup)
    ]
    
    for t in teachers:
        cursor.execute("""
            INSERT INTO teachers (name, start_time, end_time)
            VALUES (?, ?, ?)
        """, t)
    
    # ---------- SUBJECTS ----------
    subjects = [
        "Math",
        "Physics", 
        "Chemistry",
        "Biology",
        "Computer Science",
        "Data Structures",
        "Operating Systems",
        "Software Engineering"
    ]
    for s in subjects:
        cursor.execute("INSERT INTO subjects (subject_name) VALUES (?)", (s,))
    
    # ---------- CLASSES ----------
    classes = ["CSE-A", "CSE-B", "CSE-C", "CSE-D"]
    for c in classes:
        cursor.execute("INSERT INTO classes (class_name) VALUES (?)", (c,))
    
    # DYNAMIC ID FETCHING
    cursor.execute("SELECT teacher_id, name FROM teachers")
    teacher_map = {name: tid for tid, name in cursor.fetchall()}
    
    cursor.execute("SELECT subject_id, subject_name FROM subjects")
    subject_map = {name: sid for sid, name in cursor.fetchall()}
    
    cursor.execute("SELECT class_id, class_name FROM classes")
    class_map = {name: cid for cid, name in cursor.fetchall()}
    
    print(f"✅ Fetched IDs - Teachers: {len(teacher_map)}, Subjects: {len(subject_map)}, Classes: {len(class_map)}")
    
   # ---------- TEACHER_SUBJECTS (FIXED: ONE TEACHER → ONE SUBJECT) ----------
teacher_subjects = [
    # Math
    (teacher_map["Alice"], subject_map["Math"]),
    (teacher_map["Ivy"], subject_map["Math"]),
    
    # Physics
    (teacher_map["Bob"], subject_map["Physics"]),
    (teacher_map["Jack"], subject_map["Physics"]),
    
    # Chemistry
    (teacher_map["Carol"], subject_map["Chemistry"]),
    (teacher_map["David"], subject_map["Chemistry"]),
    
    # Biology
    (teacher_map["David"], subject_map["Biology"]),
    (teacher_map["Frank"], subject_map["Biology"]),
    
    # Computer Science
    (teacher_map["Eve"], subject_map["Computer Science"]),
    (teacher_map["Frank"], subject_map["Computer Science"]),
    
    # Data Structures
    (teacher_map["Frank"], subject_map["Data Structures"]),
    (teacher_map["Henry"], subject_map["Data Structures"]),
    
    # Operating Systems
    (teacher_map["Grace"], subject_map["Operating Systems"]),
    (teacher_map["Henry"], subject_map["Operating Systems"]),
    
    # Software Engineering
    (teacher_map["Henry"], subject_map["Software Engineering"]),
    (teacher_map["Grace"], subject_map["Software Engineering"]),
]

    
    for tid, sid in teacher_subjects:
        cursor.execute("""
            INSERT INTO teacher_subjects (teacher_id, subject_id)
            VALUES (?, ?)
        """, (tid, sid))
    
    # ---------- CLASS_SUBJECTS ----------
    class_subjects = [
        # CSE-A
        (class_map["CSE-A"], subject_map["Math"], 4),
        (class_map["CSE-A"], subject_map["Physics"], 4),
        (class_map["CSE-A"], subject_map["Chemistry"], 4),
        (class_map["CSE-A"], subject_map["Computer Science"], 4),
        (class_map["CSE-A"], subject_map["Operating Systems"], 4),
        
        # CSE-B
        (class_map["CSE-B"], subject_map["Math"], 4),
        (class_map["CSE-B"], subject_map["Physics"], 4),
        (class_map["CSE-B"], subject_map["Biology"], 4),
        (class_map["CSE-B"], subject_map["Data Structures"], 4),
        (class_map["CSE-B"], subject_map["Software Engineering"], 4),
        
        # CSE-C
        (class_map["CSE-C"], subject_map["Math"], 4),
        (class_map["CSE-C"], subject_map["Chemistry"], 4),
        (class_map["CSE-C"], subject_map["Biology"], 4),
        (class_map["CSE-C"], subject_map["Computer Science"], 4),
        (class_map["CSE-C"], subject_map["Data Structures"], 4),
        
        # CSE-D
        (class_map["CSE-D"], subject_map["Physics"], 4),
        (class_map["CSE-D"], subject_map["Chemistry"], 4),
        (class_map["CSE-D"], subject_map["Computer Science"], 4),
        (class_map["CSE-D"], subject_map["Operating Systems"], 4),
        (class_map["CSE-D"], subject_map["Software Engineering"], 4),
    ]
    
    for cid, sid, hours in class_subjects:
        cursor.execute("""
            INSERT INTO class_subjects (class_id, subject_id, weekly_hours)
            VALUES (?, ?, ?)
        """, (cid, sid, hours))
    
    conn.commit()
    conn.close()
    
    print("✅ Sample data inserted successfully")
    print(f"📊 Dataset summary:")
    print(f"  - Classes: {len(class_map)}")
    print(f"  - Subjects: {len(subject_map)}")
    print(f"  - Teachers: {len(teacher_map)}")
    print(f"  - Total teaching hours: {sum(hours for _, _, hours in class_subjects)}")
    
    return True

if __name__ == "__main__":
    insert_sample_data()
