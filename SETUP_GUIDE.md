# 🎯 College Timetable System - Complete Setup Guide

## 📋 PREREQUISITES
- ✅ MySQL Server installed and running
- ✅ Node.js installed
- ✅ Python 3.14+ installed
- ✅ MySQL Workbench installed

## 🔧 STEP 1: DATABASE SETUP

### 1.1 Import SQL Database
1. Open MySQL Workbench
2. Create new schema: `college_timetable`
3. File → Import → Data Import
4. Select `dump.sql` file
5. Execute import

### 1.2 Add Users Table
1. In MySQL Workbench, run `add_users_table.sql`
2. This creates users table with sample accounts:
   - **Admin**: admin@college.edu / admin123
   - **Teacher**: teacher@college.edu / teacher123  
   - **Student**: student@college.edu / student123

### 1.3 Verify Database
Run test script:
```bash
python test_mysql_connection.py
```

## 🔧 STEP 2: CONFIGURE ENVIRONMENT

### 2.1 Update MySQL Password
Edit `.env` file and set your MySQL password:
```
MYSQL_PASSWORD=your_actual_mysql_password
```

### 2.2 Database Configuration
Your `.env` should look like:
```
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=college_timetable
```

## 🔧 STEP 3: START APPLICATION

### 3.1 Run Both Servers
```bash
python start_application.py
```

This starts:
- 🚀 Backend: http://localhost:5000
- ⚛️ Frontend: http://localhost:5173

### 3.2 Manual Start (Alternative)
```bash
# Terminal 1 - Backend
python app.py

# Terminal 2 - Frontend
cd timetable-frontend
npm run dev
```

## 🔧 STEP 4: LOGIN & DATA FLOW

### 4.1 Login Process
1. Open: http://localhost:5173
2. Use any of these accounts:
   - **Admin**: admin@college.edu / admin123
   - **Teacher**: teacher@college.edu / teacher123
   - **Student**: student@college.edu / student123

### 4.2 Data Storage
- ✅ **Login Data**: Saved to MySQL `users` table
- ✅ **Timetable Data**: Saved to MySQL `timetable` table
- ✅ **Last Login**: Updated in `users.last_login`
- ✅ **Session**: Stored in browser localStorage

### 4.3 Timetable Features
- 📊 **View Timetable**: Load from MySQL database
- ➕ **Add Slots**: Save to MySQL database
- 📥 **Download**: Export timetable data
- 🔄 **Real-time Updates**: Instant MySQL sync

## 🔧 STEP 5: VERIFICATION

### 5.1 Test Login
1. Login with any account
2. Check browser console for success message
3. Check MySQL Workbench → `users` table → `last_login` updated

### 5.2 Test Timetable
1. Go to Timetable page
2. Add new slot
3. Check MySQL Workbench → `timetable` table → new record

## 🎯 COMPLETE WORKFLOW

```
User Login → MySQL Authentication → Session Storage → Access App
     ↓
Create Timetable → MySQL Storage → Real-time Updates → Export Options
     ↓
Data Persistence → MySQL Database → Automatic Sync → Backup Ready
```

## 🔧 TROUBLESHOOTING

### Login Issues
- Check MySQL server running
- Verify `.env` password correct
- Run `python test_mysql_connection.py`

### Database Issues
- Ensure `college_timetable` database exists
- Run `add_users_table.sql` if users table missing
- Check MySQL user permissions

### Connection Issues
- Backend: http://localhost:5000
- Frontend: http://localhost:5173
- CORS enabled for localhost:5173

## 🎉 SUCCESS INDICATORS

✅ MySQL connection test passes  
✅ Login works with database  
✅ Timetable loads from database  
✅ New slots save to database  
✅ Data persists across sessions  
✅ Export functionality works  

Your College Timetable System is now fully connected to MySQL! 🚀
