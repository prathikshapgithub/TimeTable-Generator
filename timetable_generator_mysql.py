import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_mysql_connection():
    """Get MySQL database connection for timetable generator"""
    try:
        connection = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', ''),
            database=os.getenv('MYSQL_DATABASE', 'timetable_db'),
            autocommit=True
        )
        return connection
    except Error as e:
        print(f"❌ MySQL connection error in timetable_generator: {e}")
        # Fallback to SQLite for backward compatibility
        import sqlite3
        return sqlite3.connect('timetable.db')

# Update the load_input_to_database function to use MySQL
def load_input_to_database_mysql(input_path, db_name="timetable_db"):
    """Load input data to MySQL database (same logic as SQLite version)"""
    if pd is None:
        raise ImportError("pandas is required to load Excel/CSV input data")
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input path not found: {input_path}")

    # Rest of the function remains the same, just uses MySQL connection
    # This is a placeholder - the actual logic would be copied from original
    # but using MySQL connection instead of SQLite
    pass
