import sqlite3
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def migrate_sqlite_to_mysql():
    """Migrate data from SQLite to MySQL"""
    
    # Connect to SQLite
    sqlite_conn = sqlite3.connect('timetable.db')
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()
    
    # Connect to MySQL
    try:
        mysql_conn = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', ''),
            database=os.getenv('MYSQL_DATABASE', 'timetable_db')
        )
        mysql_cursor = mysql_conn.cursor()
        print("✅ Connected to both SQLite and MySQL")
    except Error as e:
        print(f"❌ MySQL connection error: {e}")
        return False
    
    try:
        # Migrate tables in order of dependencies
        
        # 1. Subjects
        sqlite_cursor.execute("SELECT * FROM subjects")
        subjects = sqlite_cursor.fetchall()
        for subject in subjects:
            mysql_cursor.execute(
                "INSERT IGNORE INTO subjects (subject_id, subject_name) VALUES (%s, %s)",
                (subject['subject_id'], subject['subject_name'])
            )
        print(f"✅ Migrated {len(subjects)} subjects")
        
        # 2. Teachers
        sqlite_cursor.execute("SELECT * FROM teachers")
        teachers = sqlite_cursor.fetchall()
        for teacher in teachers:
            mysql_cursor.execute(
                "INSERT IGNORE INTO teachers (teacher_id, name, start_time, end_time) VALUES (%s, %s, %s, %s)",
                (teacher['teacher_id'], teacher['name'], teacher['start_time'], teacher['end_time'])
            )
        print(f"✅ Migrated {len(teachers)} teachers")
        
        # 3. Classes
        sqlite_cursor.execute("SELECT * FROM classes")
        classes = sqlite_cursor.fetchall()
        for cls in classes:
            mysql_cursor.execute(
                "INSERT IGNORE INTO classes (class_id, class_name) VALUES (%s, %s)",
                (cls['class_id'], cls['class_name'])
            )
        print(f"✅ Migrated {len(classes)} classes")
        
        # 4. Days
        sqlite_cursor.execute("SELECT * FROM days")
        days = sqlite_cursor.fetchall()
        for day in days:
            mysql_cursor.execute(
                "INSERT IGNORE INTO days (day_id, day_name) VALUES (%s, %s)",
                (day['day_id'], day['day_name'])
            )
        print(f"✅ Migrated {len(days)} days")
        
        # 5. Time Slots
        sqlite_cursor.execute("SELECT * FROM time_slots")
        time_slots = sqlite_cursor.fetchall()
        for slot in time_slots:
            mysql_cursor.execute(
                "INSERT IGNORE INTO time_slots (slot_id, start_time, end_time, is_break) VALUES (%s, %s, %s, %s)",
                (slot['slot_id'], slot['start_time'], slot['end_time'], slot['is_break'])
            )
        print(f"✅ Migrated {len(time_slots)} time slots")
        
        # 6. Teacher Subjects
        sqlite_cursor.execute("SELECT * FROM teacher_subjects")
        teacher_subjects = sqlite_cursor.fetchall()
        for ts in teacher_subjects:
            mysql_cursor.execute(
                "INSERT IGNORE INTO teacher_subjects (teacher_id, subject_id) VALUES (%s, %s)",
                (ts['teacher_id'], ts['subject_id'])
            )
        print(f"✅ Migrated {len(teacher_subjects)} teacher-subject relationships")
        
        # 7. Class Subjects
        sqlite_cursor.execute("SELECT * FROM class_subjects")
        class_subjects = sqlite_cursor.fetchall()
        for cs in class_subjects:
            mysql_cursor.execute(
                "INSERT IGNORE INTO class_subjects (class_id, subject_id, weekly_hours) VALUES (%s, %s, %s)",
                (cs['class_id'], cs['subject_id'], cs['weekly_hours'])
            )
        print(f"✅ Migrated {len(class_subjects)} class-subject relationships")
        
        # 8. Timetable
        sqlite_cursor.execute("SELECT * FROM timetable")
        timetable = sqlite_cursor.fetchall()
        for tt in timetable:
            mysql_cursor.execute(
                """INSERT IGNORE INTO timetable 
                   (class_id, day_id, slot_id, subject_id, teacher_id) 
                   VALUES (%s, %s, %s, %s, %s)""",
                (tt['class_id'], tt['day_id'], tt['slot_id'], tt['subject_id'], tt['teacher_id'])
            )
        print(f"✅ Migrated {len(timetable)} timetable entries")
        
        mysql_conn.commit()
        print("✅ Migration completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Migration error: {e}")
        mysql_conn.rollback()
        return False
    finally:
        sqlite_conn.close()
        mysql_cursor.close()
        mysql_conn.close()

if __name__ == "__main__":
    migrate_sqlite_to_mysql()
