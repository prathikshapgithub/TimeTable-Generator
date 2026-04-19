import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_mysql_connection():
    """Create MySQL database connection"""
    try:
        connection = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', ''),
            database=os.getenv('MYSQL_DATABASE', 'timetable_db')
        )
        print("✅ MySQL connection successful")
        return connection
    except Error as e:
        print(f"❌ MySQL connection error: {e}")
        return None

def init_mysql_database():
    """Initialize MySQL database with same structure as SQLite"""
    connection = create_mysql_connection()
    if not connection:
        return False
    
    cursor = connection.cursor()
    
    try:
        # Create database if not exists
        cursor.execute("CREATE DATABASE IF NOT EXISTS timetable_db")
        cursor.execute("USE timetable_db")
        
        # ---------- TEACHERS ----------
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS teachers (
            teacher_id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            start_time VARCHAR(10) NOT NULL,
            end_time VARCHAR(10) NOT NULL
        )
        """)
        
        # ---------- SUBJECTS ----------
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            subject_id INT AUTO_INCREMENT PRIMARY KEY,
            subject_name VARCHAR(255) NOT NULL UNIQUE
        )
        """)
        
        # ---------- TEACHER_SUBJECTS ----------
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS teacher_subjects (
            teacher_id INT,
            subject_id INT,
            PRIMARY KEY (teacher_id, subject_id),
            FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id),
            FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
        )
        """)
        
        # ---------- CLASSES ----------
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS classes (
            class_id INT AUTO_INCREMENT PRIMARY KEY,
            class_name VARCHAR(255) NOT NULL UNIQUE
        )
        """)
        
        # ---------- CLASS_SUBJECTS ----------
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS class_subjects (
            class_id INT,
            subject_id INT,
            weekly_hours INT NOT NULL,
            PRIMARY KEY (class_id, subject_id),
            FOREIGN KEY (class_id) REFERENCES classes(class_id),
            FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
        )
        """)
        
        # ---------- DAYS ----------
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS days (
            day_id INT AUTO_INCREMENT PRIMARY KEY,
            day_name VARCHAR(50) NOT NULL UNIQUE
        )
        """)
        
        # ---------- TIME SLOTS ----------
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS time_slots (
            slot_id INT AUTO_INCREMENT PRIMARY KEY,
            start_time VARCHAR(10) NOT NULL,
            end_time VARCHAR(10) NOT NULL,
            is_break INT DEFAULT 0
        )
        """)
        
        # ---------- TIMETABLE ----------
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS timetable (
            timetable_id INT AUTO_INCREMENT PRIMARY KEY,
            class_id INT,
            day_id INT,
            slot_id INT,
            subject_id INT,
            teacher_id INT,
            FOREIGN KEY (class_id) REFERENCES classes(class_id),
            FOREIGN KEY (day_id) REFERENCES days(day_id),
            FOREIGN KEY (slot_id) REFERENCES time_slots(slot_id),
            FOREIGN KEY (subject_id) REFERENCES subjects(subject_id),
            FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id),
            UNIQUE KEY unique_class_day_slot (class_id, day_id, slot_id),
            UNIQUE KEY unique_teacher_day_slot (teacher_id, day_id, slot_id)
        )
        """)
        
        # ---------- USERS TABLE (NEW) ----------
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            email VARCHAR(255) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        connection.commit()
        print("✅ MySQL database initialized successfully")
        return True
        
    except Error as e:
        print(f"❌ Database initialization error: {e}")
        return False
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    init_mysql_database()
