# Timetable Generation Guide

## ✅ Working Examples

### Example 1: Simple (Guaranteed to work)
```json
{
  "subject_class_map": [
    {"class_name": "Class A", "subject_name": "Math", "periods_per_week": 1}
  ],
  "teacher_subject": [
    {"teacher_name": "Teacher1", "subject_name": "Math", "login_time": "09:00", "logout_time": "17:00"}
  ],
  "days_config": [
    {"day_name": "Monday", "start_time": "09:00", "end_time": "10:00"}
  ]
}
```

### Example 2: Moderate (Recommended)
```json
{
  "subject_class_map": [
    {"class_name": "Class A", "subject_name": "Math", "periods_per_week": 2},
    {"class_name": "Class A", "subject_name": "Science", "periods_per_week": 2}
  ],
  "teacher_subject": [
    {"teacher_name": "Teacher1", "subject_name": "Math", "login_time": "09:00", "logout_time": "17:00"},
    {"teacher_name": "Teacher2", "subject_name": "Science", "login_time": "09:00", "logout_time": "17:00"}
  ],
  "days_config": [
    {"day_name": "Monday", "start_time": "09:00", "end_time": "13:00"},
    {"day_name": "Tuesday", "start_time": "09:00", "end_time": "13:00"},
    {"day_name": "Wednesday", "start_time": "09:00", "end_time": "13:00"},
    {"day_name": "Thursday", "start_time": "09:00", "end_time": "13:00"},
    {"day_name": "Friday", "start_time": "09:00", "end_time": "13:00"}
  ]
}
```

## ❌ Common Issues & Solutions

### Issue 1: "Algorithm could not find solution"

**Causes:**
- Too many periods per week for available time slots
- Teacher availability doesn't match college hours
- Conflicting constraints

**Solutions:**
1. **Reduce periods per week**: Change 5-6 periods to 2-3 periods per subject
2. **Increase college hours**: Change end_time from 13:00 to 17:00
3. **Add more days**: Include Saturday if needed
4. **Check teacher availability**: Ensure login_time is before college start_time

### Issue 2: Too many subjects for one class

**Bad Example:**
```
Class A: Math (5 periods), Science (5), English (5), History (5) = 20 periods
Available: 5 days × 6 slots = 30 slots (but need to fit breaks, etc.)
```

**Good Example:**
```
Class A: Math (2), Science (2), English (2), History (1) = 7 periods
Available: 5 days × 6 slots = 30 slots (plenty of room)
```

### Issue 3: Teacher availability conflicts

**Bad Example:**
```
Teacher: login_time="10:00", logout_time="15:00"
College: start_time="09:00", end_time="17:00"
```

**Good Example:**
```
Teacher: login_time="08:30", logout_time="17:30"  # Covers college hours fully
College: start_time="09:00", end_time="17:00"
```

## 📋 Best Practices

### 1. Start Simple
- Begin with 1-2 subjects, 2-3 periods per week
- Test with shorter college hours (4 hours)
- Gradually increase complexity

### 2. Balance Workload
- Total periods per class should be ≤ available slots × 0.7
- Leave room for breaks and free periods
- Distribute subjects evenly across days

### 3. Teacher Management
- One teacher = one subject (strict requirement)
- Teacher availability must fully cover college hours
- Plan for buffer time before/after college hours

### 4. Time Management
- Shorter college days (4-5 hours) work better initially
- 6 periods per day = 40-minute periods for 4-hour day
- 6 periods per day = 50-minute periods for 5-hour day

## 🔧 Troubleshooting Checklist

If you get "algorithm could not find solution":

1. ✅ **Check total periods**: Sum all periods_per_week for each class
2. ✅ **Check available slots**: days × 6 periods per day
3. ✅ **Ensure periods ≤ slots × 0.7**: Leave 30% buffer
4. ✅ **Verify teacher hours**: login_time ≤ start_time, logout_time ≥ end_time
5. ✅ **Check for conflicts**: No duplicate teachers with different subjects
6. ✅ **Reduce complexity**: Try fewer subjects or periods first

## 🎯 Quick Fix Formula

```
Safe Formula:
- 1-3 subjects per class
- 2-3 periods per subject per week
- 4-5 hour college days
- 5 working days
- Teachers available 08:30-17:30
```

Follow this formula and the algorithm will almost always find a solution!
