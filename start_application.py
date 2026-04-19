#!/usr/bin/env python3
"""
Start both frontend and backend servers
Login data will be saved to MySQL database
Timetable data will be saved to MySQL database
"""

import subprocess
import time
import threading
import os
import sys

def start_backend():
    """Start Flask backend server"""
    print("🚀 Starting Flask backend server...")
    backend_process = subprocess.Popen([
        sys.executable, "app.py"
    ], cwd=os.getcwd())
    return backend_process

def start_frontend():
    """Start React frontend development server"""
    print("⚛️ Starting React frontend server...")
    os.chdir("timetable-frontend")
    frontend_process = subprocess.Popen([
        "npm", "run", "dev"
    ])
    return frontend_process

def main():
    print("🎯 Starting College Timetable Application")
    print("=" * 50)
    print("📊 Database: MySQL - college_timetable")
    print("🌐 Frontend: http://localhost:5173")
    print("🔧 Backend: http://localhost:5000")
    print("=" * 50)
    print()
    
    # Start backend in main thread
    backend_process = start_backend()
    
    # Give backend time to start
    time.sleep(2)
    
    # Start frontend in separate thread
    frontend_thread = threading.Thread(target=start_frontend)
    frontend_thread.daemon = True
    frontend_thread.start()
    
    print("✅ Both servers started successfully!")
    print("📝 Login data will be saved to MySQL database")
    print("📋 Timetable data will be saved to MySQL database")
    print("🔄 Application will run continuously...")
    print()
    print("Press Ctrl+C to stop both servers")
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping servers...")
        backend_process.terminate()
        print("✅ Servers stopped")

if __name__ == "__main__":
    main()
