# MySQL Migration Guide

## 🎯 OVERVIEW

This guide helps you safely migrate from SQLite to MySQL without breaking any existing functionality.

## 📋 STEP 1: INSTALL DEPENDENCIES

```bash
pip install -r requirements_mysql.txt
```

## 📋 STEP 2: SETUP MYSQL

1. **Install MySQL Server** (if not already installed)
   - Windows: Download from https://dev.mysql.com/downloads/mysql/
   - Mac: `brew install mysql`
   - Linux: `sudo apt-get install mysql-server`

2. **Create Database**
   ```sql
   CREATE DATABASE timetable_db;
   ```

3. **Create User** (optional)
   ```sql
   CREATE USER 'timetable_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON timetable_db.* TO 'timetable_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

## 📋 STEP 3: CONFIGURE ENVIRONMENT

Edit `.env` file with your MySQL credentials:

```env
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_actual_mysql_password
MYSQL_DATABASE=timetable_db
USE_SQLITE_FALLBACK=true
```

## 📋 STEP 4: INITIALIZE MYSQL DATABASE

```bash
python mysql_init.py
```

This will create all tables with the SAME structure as SQLite.

## 📋 STEP 5: MIGRATE EXISTING DATA

```bash
python migrate_to_mysql.py
```

This will:
- Copy all data from SQLite `timetable.db` to MySQL
- Preserve all existing schedules
- Keep IDs and relationships intact

## 📋 STEP 6: TEST THE SYSTEM

1. **Start Backend**
   ```bash
   python app.py
   ```

2. **Test APIs**
   - http://localhost:5000/api/classes
   - http://localhost:5000/api/timetable/YourClassName

## 🔍 SAFETY FEATURES

### **SQLite Fallback**
- If MySQL connection fails, system falls back to SQLite
- Your app keeps working even if MySQL is down

### **No Breaking Changes**
- All APIs work exactly the same
- Frontend requires NO changes
- Timetable generation logic unchanged

### **Data Integrity**
- Migration uses `INSERT IGNORE` to prevent duplicates
- Preserves all foreign key relationships
- Maintains same table structure

## 🚀 AFTER MIGRATION

### **What Works Exactly Same:**
- Form submission → timetable generation
- Excel upload → timetable generation  
- API endpoints → data retrieval
- All timetable logic and algorithms

### **What's New:**
- Data persists in MySQL (more robust)
- Better concurrent access support
- Scalable for multiple users
- Users table for authentication ready

## 🛠️ TROUBLESHOOTING

### **Connection Issues:**
```bash
# Test MySQL connection
mysql -h localhost -u root -p timetable_db
```

### **Migration Issues:**
- Ensure MySQL server is running
- Check credentials in `.env`
- Verify database exists

### **Fallback Mode:**
- System will automatically use SQLite if MySQL fails
- Check console for "MySQL not available, falling back to SQLite"

## ✅ VERIFICATION CHECKLIST

- [ ] MySQL server installed and running
- [ ] Database `timetable_db` created
- [ ] `.env` configured with correct credentials
- [ ] `mysql_init.py` ran successfully
- [ ] `migrate_to_mysql.py` completed without errors
- [ ] Backend starts without errors
- [ ] API endpoints return data
- [ ] Form submission still works
- [ ] Timetable generation works

## 🎉 MIGRATION COMPLETE!

Your system now runs on MySQL with:
- ✅ Same functionality as before
- ✅ Better data persistence
- ✅ Ready for multi-user support
- ✅ SQLite fallback for safety
