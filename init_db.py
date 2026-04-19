import sqlite3

conn = sqlite3.connect("timetable.db")
cursor = conn.cursor()

# ---------- TEACHERS ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS teachers (
    teacher_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL
)
""")

# ---------- SUBJECTS ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS subjects (
    subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_name TEXT NOT NULL UNIQUE
)
""")

# ---------- TEACHER_SUBJECTS ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS teacher_subjects (
    teacher_id INTEGER,
    subject_id INTEGER,
    PRIMARY KEY (teacher_id, subject_id),
    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id),
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
)
""")

# ---------- CLASSES ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS classes (
    class_id INTEGER PRIMARY KEY AUTOINCREMENT,
    class_name TEXT NOT NULL UNIQUE
)
""")

# ---------- CLASS_SUBJECTS ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS class_subjects (
    class_id INTEGER,
    subject_id INTEGER,
    weekly_hours INTEGER NOT NULL,
    PRIMARY KEY (class_id, subject_id),
    FOREIGN KEY (class_id) REFERENCES classes(class_id),
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
)
""")

# ---------- DAYS ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS days (
    day_id INTEGER PRIMARY KEY AUTOINCREMENT,
    day_name TEXT NOT NULL UNIQUE
)
""")

# ---------- TIME SLOTS ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS time_slots (
    slot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    is_break INTEGER DEFAULT 0
)
""")

# ---------- TIMETABLE ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS timetable (
    timetable_id INTEGER PRIMARY KEY AUTOINCREMENT,
    class_id INTEGER,
    day_id INTEGER,
    slot_id INTEGER,
    subject_id INTEGER,
    teacher_id INTEGER,
    FOREIGN KEY (class_id) REFERENCES classes(class_id),
    FOREIGN KEY (day_id) REFERENCES days(day_id),
    FOREIGN KEY (slot_id) REFERENCES time_slots(slot_id),
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id),
    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id),
    UNIQUE (class_id, day_id, slot_id),
    UNIQUE (teacher_id, day_id, slot_id)
)
""")

conn.commit()
conn.close()

print("Database initialized successfully")
