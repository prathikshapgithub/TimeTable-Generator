#!/usr/bin/env python3
"""
Test MySQL connection to college_timetable database
"""

from mysql_connection import get_db_connection

def test_connection():
    try:
        print("🔍 Testing MySQL connection to college_timetable database...")
        
        # Connect to database
        conn = get_db_connection()
        
        # Test query
        cursor = conn.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print(f"✅ Connected successfully!")
        print(f"📋 Found {len(tables)} tables:")
        for table in tables:
            table_name = list(table.values())[0]
            print(f"   - {table_name}")
        
        # Test classes table
        cursor = conn.execute("SELECT COUNT(*) as count FROM classes")
        result = cursor.fetchone()
        print(f"👥 Classes table has {result['count']} records")
        
        conn.close()
        print("🎉 Connection test completed successfully!")
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("💡 Please check:")
        print("   1. MySQL server is running")
        print("   2. Database 'college_timetable' exists")
        print("   3. MySQL credentials in .env are correct")
        print("   4. MySQL user has proper permissions")

if __name__ == "__main__":
    test_connection()
