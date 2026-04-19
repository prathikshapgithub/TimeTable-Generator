import mysql.connector

def get_db_connection():
    """Get MySQL database connection"""
    print("🔍 DEBUG: Connecting to MySQL database...")
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root123",
            database="college_timetable"
        )
        print("✅ DEBUG: Successfully connected to MySQL")
        return conn
    except Exception as e:
        print(f"❌ DEBUG: MySQL connection failed: {e}")
        raise e
