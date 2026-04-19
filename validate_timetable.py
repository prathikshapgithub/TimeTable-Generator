import sqlite3
from collections import defaultdict

class TimetableValidator:
    """Comprehensive timetable validation - single source of truth"""
    
    def __init__(self, db_name="timetable.db"):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.violations = []
        
    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()
        
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def add_violation(self, check_name, description):
        """Add a violation to the list"""
        self.violations.append((check_name, description))
        
    def check_weekly_requirements(self):
        """Check 1: All weekly subject requirements are satisfied"""
        print("1. CHECKING: Weekly subject requirements")
        
        self.cursor.execute("""
        SELECT c.class_name, s.subject_name, cs.weekly_hours as required,
               COUNT(tt.subject_id) as scheduled
        FROM class_subjects cs
        JOIN classes c ON cs.class_id = c.class_id
        JOIN subjects s ON cs.subject_id = s.subject_id
        LEFT JOIN timetable tt ON cs.class_id = tt.class_id AND cs.subject_id = tt.subject_id
        GROUP BY c.class_name, s.subject_name, cs.weekly_hours
        HAVING scheduled != required
        ORDER BY c.class_name, s.subject_name
        """)
        
        violations = self.cursor.fetchall()
        if violations:
            for class_name, subject_name, required, scheduled in violations:
                self.add_violation(
                    "Weekly Requirements",
                    f"{class_name} - {subject_name}: {scheduled}/{required} hours"
                )
            print(f"❌ Found {len(violations)} requirement violations")
        else:
            print("✅ All weekly requirements satisfied")
    
    def check_teacher_conflicts(self):
        """Check 2: No teacher time conflicts"""
        print("\n2. CHECKING: Teacher time conflicts")
        
        self.cursor.execute("""
        SELECT t.name, d.day_name, ts.start_time, COUNT(*) as count
        FROM timetable tt
        JOIN teachers t ON tt.teacher_id = t.teacher_id
        JOIN days d ON tt.day_id = d.day_name
        JOIN time_slots ts ON tt.slot_id = ts.slot_id
        GROUP BY t.name, d.day_name, ts.start_time
        HAVING COUNT(*) > 1
        """)
        
        violations = self.cursor.fetchall()
        if violations:
            for teacher, day, time, count in violations:
                self.add_violation(
                    "Teacher Conflicts",
                    f"{teacher} scheduled {count} times at {day} {time}"
                )
            print(f"❌ Found {len(violations)} teacher conflicts")
        else:
            print("✅ No teacher time conflicts")
    
    def check_class_conflicts(self):
        """Check 3: No class time conflicts"""
        print("\n3. CHECKING: Class time conflicts")
        
        self.cursor.execute("""
        SELECT c.class_name, d.day_name, ts.start_time, COUNT(*) as count
        FROM timetable tt
        JOIN classes c ON tt.class_id = c.class_id
        JOIN days d ON tt.day_id = d.day_name
        JOIN time_slots ts ON tt.slot_id = ts.slot_id
        GROUP BY c.class_name, d.day_name, ts.start_time
        HAVING COUNT(*) > 1
        """)
        
        violations = self.cursor.fetchall()
        if violations:
            for class_name, day, time, count in violations:
                self.add_violation(
                    "Class Conflicts",
                    f"{class_name} scheduled {count} times at {day} {time}"
                )
            print(f"❌ Found {len(violations)} class conflicts")
        else:
            print("✅ No class time conflicts")
    
    def check_break_slots(self):
        """Check 4: Break slots remain untouched"""
        print("\n4. CHECKING: Break slots untouched")
        
        self.cursor.execute("""
        SELECT ts.start_time, COUNT(*) as count
        FROM timetable tt
        JOIN time_slots ts ON tt.slot_id = ts.slot_id
        WHERE ts.is_break = 1
        GROUP BY ts.start_time
        """)
        
        violations = self.cursor.fetchall()
        if violations:
            for time, count in violations:
                self.add_violation(
                    "Break Slots",
                    f"{count} classes scheduled during break at {time}"
                )
            print(f"❌ Found {len(violations)} break slot violations")
        else:
            print("✅ No classes scheduled during breaks")
    
    def check_teacher_consecutive_limit(self):
        """Check 5: Max 2 consecutive classes per teacher"""
        print("\n5. CHECKING: Teacher consecutive limit (max 2)")
        
        # Get all teacher schedules
        self.cursor.execute("""
        SELECT t.name, d.day_name, ts.slot_id, ts.start_time
        FROM timetable tt
        JOIN teachers t ON tt.teacher_id = t.teacher_id
        JOIN days d ON tt.day_id = d.day_name
        JOIN time_slots ts ON tt.slot_id = ts.slot_id
        ORDER BY t.name, d.day_name, ts.slot_id
        """)
        
        schedule = self.cursor.fetchall()
        teacher_days = defaultdict(list)
        
        for teacher, day, slot_id, time in schedule:
            teacher_days[(teacher, day)].append(slot_id)
        
        violations = []
        for (teacher, day), slots in teacher_days.items():
            slots.sort()
            consecutive = 1
            for i in range(1, len(slots)):
                if slots[i] == slots[i-1] + 1:
                    consecutive += 1
                    if consecutive > 2:
                        violations.append(f"{teacher} on {day}")
                        break
                else:
                    consecutive = 1
        
        if violations:
            for violation in violations:
                self.add_violation(
                    "Teacher Consecutive Limit",
                    f"{violation} has >2 consecutive classes"
                )
            print(f"❌ Found {len(violations)} consecutive limit violations")
        else:
            print("✅ No teacher exceeds 2 consecutive classes")
    
    def check_subject_daily_limit(self):
        """Check 6: Max 1 subject per day per class"""
        print("\n6. CHECKING: Max 1 subject per day per class")
        
        self.cursor.execute("""
        SELECT c.class_name, d.day_name, s.subject_name, COUNT(*) as count
        FROM timetable tt
        JOIN classes c ON tt.class_id = c.class_id
        JOIN days d ON tt.day_id = d.day_name
        JOIN subjects s ON tt.subject_id = s.subject_id
        GROUP BY c.class_name, d.day_name, s.subject_name
        HAVING COUNT(*) > 1
        ORDER BY c.class_name, d.day_name
        """)
        
        violations = self.cursor.fetchall()
        if violations:
            for class_name, day_name, subject_name, count in violations:
                self.add_violation(
                    "Subject Daily Limit",
                    f"{class_name} - {day_name}: {subject_name} appears {count} times"
                )
            print(f"❌ Found {len(violations)} subject daily limit violations")
        else:
            print("✅ No subject appears more than once per day per class")
    
    def check_consecutive_subjects(self):
        """Check 7: No consecutive subjects for same class"""
        print("\n7. CHECKING: No consecutive subjects for same class")
        
        # Get all class schedules
        self.cursor.execute("""
        SELECT c.class_name, d.day_name, ts.slot_id, s.subject_name
        FROM timetable tt
        JOIN classes c ON tt.class_id = c.class_id
        JOIN days d ON tt.day_id = d.day_name
        JOIN time_slots ts ON tt.slot_id = ts.slot_id
        JOIN subjects s ON tt.subject_id = s.subject_id
        ORDER BY c.class_name, d.day_name, ts.slot_id
        """)
        
        schedule = self.cursor.fetchall()
        class_days = defaultdict(list)
        
        for class_name, day, slot_id, subject in schedule:
            class_days[(class_name, day)].append((slot_id, subject))
        
        violations = []
        for (class_name, day), slots in class_days.items():
            slots.sort()
            for i in range(1, len(slots)):
                prev_slot, prev_subject = slots[i-1]
                curr_slot, curr_subject = slots[i]
                
                if curr_slot == prev_slot + 1 and curr_subject == prev_subject:
                    violations.append(f"{class_name} - {day}: {curr_subject}")
                    break
        
        if violations:
            for violation in violations:
                self.add_violation(
                    "Consecutive Subjects",
                    violation
                )
            print(f"❌ Found {len(violations)} consecutive subject violations")
        else:
            print("✅ No consecutive subjects found")
    
    def check_core_mapping_rule(self):
        """Check 8: Exactly one teacher per subject per class"""
        print("\n8. CHECKING: Exactly one teacher per subject per class")
        
        self.cursor.execute("""
        SELECT c.class_name, s.subject_name, COUNT(DISTINCT tt.teacher_id) as teacher_count,
               GROUP_CONCAT(DISTINCT t.name) as teachers
        FROM timetable tt
        JOIN classes c ON tt.class_id = c.class_id
        JOIN subjects s ON tt.subject_id = s.subject_id
        JOIN teachers t ON tt.teacher_id = t.teacher_id
        GROUP BY c.class_name, s.subject_name
        HAVING COUNT(DISTINCT tt.teacher_id) > 1
        ORDER BY c.class_name, s.subject_name
        """)
        
        violations = self.cursor.fetchall()
        if violations:
            for class_name, subject_name, teacher_count, teachers in violations:
                self.add_violation(
                    "Core Mapping Rule",
                    f"{class_name} - {subject_name}: {teacher_count} teachers ({teachers})"
                )
            print(f"❌ Found {len(violations)} core mapping violations")
        else:
            print("✅ Each class-subject has exactly one teacher")
    
    def check_teacher_multi_subject_constraint(self):
        """Check 9: Teacher cannot teach multiple subjects to same class"""
        print("\n9. CHECKING: Teacher cannot teach multiple subjects to same class")
        
        self.cursor.execute("""
        SELECT c.class_name, t.name as teacher, COUNT(DISTINCT s.subject_name) as subject_count,
               GROUP_CONCAT(DISTINCT s.subject_name) as subjects
        FROM timetable tt
        JOIN classes c ON tt.class_id = c.class_id
        JOIN teachers t ON tt.teacher_id = t.teacher_id
        JOIN subjects s ON tt.subject_id = s.subject_id
        GROUP BY c.class_name, t.name
        HAVING COUNT(DISTINCT s.subject_name) > 1
        ORDER BY c.class_name, t.name
        """)
        
        violations = self.cursor.fetchall()
        if violations:
            for class_name, teacher, subject_count, subjects in violations:
                self.add_violation(
                    "Teacher Multi-Subject",
                    f"{class_name} - {teacher}: {subject_count} subjects ({subjects})"
                )
            print(f"❌ Found {len(violations)} teacher multi-subject violations")
        else:
            print("✅ No teacher teaches multiple subjects to same class")
    
    def check_completeness(self):
        """Check 10: Timetable completeness"""
        print("\n10. CHECKING: Timetable completeness")
        
        self.cursor.execute("SELECT COUNT(*) FROM timetable")
        total_entries = self.cursor.fetchone()[0]
        
        self.cursor.execute("""
        SELECT COUNT(DISTINCT class_id) FROM timetable
        """)
        classes_scheduled = self.cursor.fetchone()[0]
        
        self.cursor.execute("""
        SELECT COUNT(DISTINCT subject_id) FROM timetable
        """)
        subjects_scheduled = self.cursor.fetchone()[0]
        
        expected_entries = 80  # 4 classes * 5 subjects * 4 hours each
        
        if total_entries != expected_entries:
            self.add_violation(
                "Completeness",
                f"Expected {expected_entries} entries, found {total_entries}"
            )
            print(f"❌ Incomplete timetable: {total_entries}/{expected_entries} entries")
        else:
            print(f"✅ Complete timetable: {total_entries} entries")
        
        print(f"   Classes scheduled: {classes_scheduled}")
        print(f"   Subjects scheduled: {subjects_scheduled}")
    
    def validate_all_constraints(self):
        """Master validation function - runs all checks"""
        print("=" * 60)
        print("COMPREHENSIVE TIMETABLE VALIDATION")
        print("=" * 60)
        
        self.violations = []
        
        try:
            self.connect()
            
            # Run all validation checks
            self.check_weekly_requirements()
            self.check_teacher_conflicts()
            self.check_class_conflicts()
            self.check_break_slots()
            self.check_teacher_consecutive_limit()
            self.check_subject_daily_limit()
            self.check_consecutive_subjects()
            self.check_core_mapping_rule()
            self.check_teacher_multi_subject_constraint()
            self.check_completeness()
            
            # Summary
            print("\n" + "=" * 60)
            print("VALIDATION SUMMARY")
            print("=" * 60)
            
            if self.violations:
                print(f"❌ FOUND {len(self.violations)} VIOLATIONS:")
                for i, (check_name, description) in enumerate(self.violations, 1):
                    print(f"  {i}. [{check_name}] {description}")
                return False
            else:
                print("✅ ALL CONSTRAINTS SATISFIED!")
                print("✅ Timetable is valid and complete")
                return True
                
        finally:
            self.close()

def validate_timetable():
    """Convenience function for external calls"""
    validator = TimetableValidator()
    return validator.validate_all_constraints()

if __name__ == "__main__":
    validate_timetable()
