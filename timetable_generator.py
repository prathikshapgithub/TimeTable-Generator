import time
import os
from collections import defaultdict

import pandas as pd

# Import MySQL connection
from mysql_connection import get_db_connection


def _parse_time_to_minutes(value):
    text = str(value).strip()
    parts = text.split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid time format: {value}")
    hour = int(parts[0])
    minute = int(parts[1])
    return hour * 60 + minute


def _format_minutes_to_time(minutes):
    hour = minutes // 60
    minute = minutes % 60
    return f"{hour:02d}:{minute:02d}"


def _ensure_columns(df, sheet_name, required_columns):
    normalized = [str(c).strip() for c in df.columns]
    df.columns = normalized
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        joined = ", ".join(missing)
        raise ValueError(f"Sheet '{sheet_name}' is missing required columns: {joined}")


def load_input_to_database(input_path, db_name="timetable.db"):
    if pd is None:
        raise ImportError("pandas is required to load Excel/CSV input data")
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input path not found: {input_path}")

    if os.path.isdir(input_path):
        mode = "csv_dir"
    else:
        _, ext = os.path.splitext(input_path)
        ext = ext.lower()
        if ext in [".xlsx", ".xls"]:
            mode = "excel"
        else:
            raise ValueError("Unsupported input. Provide an .xlsx file or a directory with CSV files.")

    if mode == "excel":
        excel = pd.ExcelFile(input_path)
        required_sheets = ["subject_class_map", "teacher_subject", "days_config"]
        missing_sheets = [s for s in required_sheets if s not in excel.sheet_names]
        if missing_sheets:
            joined = ", ".join(missing_sheets)
            raise ValueError(f"Missing required sheets: {joined}")

        df_subject_class = excel.parse("subject_class_map")
        df_teacher_subject = excel.parse("teacher_subject")
        df_days_config = excel.parse("days_config")
    else:
        subject_path = os.path.join(input_path, "subject_class_map.csv")
        teacher_path = os.path.join(input_path, "teacher_subject.csv")
        days_path = os.path.join(input_path, "days_config.csv")

        missing_files = []
        for path in [subject_path, teacher_path, days_path]:
            if not os.path.exists(path):
                missing_files.append(path)
        if missing_files:
            joined = ", ".join(missing_files)
            raise FileNotFoundError(f"Missing required CSV files: {joined}")

        df_subject_class = pd.read_csv(subject_path)
        df_teacher_subject = pd.read_csv(teacher_path)
        df_days_config = pd.read_csv(days_path)

    _ensure_columns(df_subject_class, "subject_class_map", ["class_name", "subject_name", "periods_per_week"])
    _ensure_columns(df_teacher_subject, "teacher_subject", ["teacher_name", "subject_name"])
    _ensure_columns(df_days_config, "days_config", ["day_name", "start_time", "end_time", "periods_per_day"])

    if df_days_config.empty:
        raise ValueError("Sheet 'days_config' has no rows")

    first_row = df_days_config.iloc[0]
    base_start = _parse_time_to_minutes(first_row["start_time"])
    base_end = _parse_time_to_minutes(first_row["end_time"])
    base_periods = int(first_row["periods_per_day"])

    if base_periods <= 0:
        raise ValueError("periods_per_day must be positive")
    if base_start >= base_end:
        raise ValueError("start_time must be before end_time in 'days_config'")

    # Debug log: Accept all days_config with per-day configuration
    print("Days Config Accepted:", df_days_config.to_dict('records'))
    
    # Remove uniform timing restriction - allow per-day configuration
    # Each day can have different start_time, end_time, and periods_per_day

    df_subject_class = df_subject_class.dropna(subset=["class_name", "subject_name", "periods_per_week"])
    df_teacher_subject = df_teacher_subject.dropna(subset=["teacher_name", "subject_name"])

    if df_subject_class.empty:
        raise ValueError("Sheet 'subject_class_map' has no valid rows")
    if df_teacher_subject.empty:
        raise ValueError("Sheet 'teacher_subject' has no valid rows")

    df_subject_class["class_name"] = df_subject_class["class_name"].astype(str).str.strip()
    df_subject_class["subject_name"] = df_subject_class["subject_name"].astype(str).str.strip()
    df_teacher_subject["teacher_name"] = df_teacher_subject["teacher_name"].astype(str).str.strip()
    df_teacher_subject["subject_name"] = df_teacher_subject["subject_name"].astype(str).str.strip()
    df_days_config["day_name"] = df_days_config["day_name"].astype(str).str.strip()

    grouped_class_subject = (
        df_subject_class.groupby(["class_name", "subject_name"], as_index=False)["periods_per_week"].sum()
    )

    day_names = [name for name in df_days_config["day_name"].unique() if name]
    if not day_names:
        raise ValueError("Sheet 'days_config' must contain at least one non-empty day_name")

    class_names = sorted(set(grouped_class_subject["class_name"]))
    subject_names = set(grouped_class_subject["subject_name"])
    subject_names.update(df_teacher_subject["subject_name"].unique())
    subject_names = sorted(subject_names)
    teacher_names = sorted(set(df_teacher_subject["teacher_name"]))

    # Use MySQL connection only
    conn = get_db_connection()
    cursor = conn.cursor()
    print("🔍 DEBUG: Using MySQL connection for data insertion")

    cursor.execute("DELETE FROM timetable")
    print(f"🧹 DEBUG: Clearing existing data from database...")
    cursor.execute("DELETE FROM timetable")
    cursor.execute("DELETE FROM class_subjects")
    cursor.execute("DELETE FROM teacher_subjects")
    cursor.execute("DELETE FROM classes")
    cursor.execute("DELETE FROM subjects")
    cursor.execute("DELETE FROM teachers")
    cursor.execute("DELETE FROM days")
    cursor.execute("DELETE FROM time_slots")

    for name in day_names:
        cursor.execute("INSERT INTO days (day_name) VALUES (%s)", (name,))
    print(f"📅 DEBUG: Inserted {len(day_names)} days")

    # Create time slots for each day independently (per-day configuration)
    slot_id = 1
    for _, row in df_days_config.iterrows():
        start = _parse_time_to_minutes(row["start_time"])
        end = _parse_time_to_minutes(row["end_time"])
        periods = int(row["periods_per_day"])
        
        if start >= end:
            raise ValueError(f"start_time must be before end_time for {row['day_name']}")
        
        total_minutes = end - start
        slot_minutes = total_minutes // periods
        
        current = start
        for _ in range(periods):
            start_text = _format_minutes_to_time(current)
            end_text = _format_minutes_to_time(current + slot_minutes)
            cursor.execute(
                "INSERT INTO time_slots (slot_id, start_time, end_time, is_break) VALUES (%s, %s, %s, %s)",
                (slot_id, start_text, end_text, 0),
            )
            current += slot_minutes
            slot_id += 1
        
        print(f"📅 DEBUG: {row['day_name']}: {periods} periods from {row['start_time']} to {row['end_time']}")
    
    total_slots = slot_id - 1
    print(f"📅 DEBUG: Inserted {total_slots} time slots across all days")

    for name in subject_names:
        cursor.execute("INSERT INTO subjects (subject_name) VALUES (%s)", (name,))
    print(f"📚 DEBUG: Inserted {len(subject_names)} subjects")

    for name in class_names:
        cursor.execute("INSERT INTO classes (class_name) VALUES (%s)", (name,))
    print(f"🏫 DEBUG: Inserted {len(class_names)} classes")

    teacher_start = _format_minutes_to_time(base_start)
    teacher_end = _format_minutes_to_time(base_end)
    for name in teacher_names:
        cursor.execute(
            "INSERT INTO teachers (name, start_time, end_time) VALUES (%s, %s, %s)",
            (name, teacher_start, teacher_end),
        )
    print(f"👨 DEBUG: Inserted {len(teacher_names)} teachers")

    cursor.execute("SELECT teacher_id, name FROM teachers")
    teacher_map = {name: tid for tid, name in cursor.fetchall()}

    cursor.execute("SELECT subject_id, subject_name FROM subjects")
    subject_map = {name: sid for sid, name in cursor.fetchall()}

    cursor.execute("SELECT class_id, class_name FROM classes")
    class_map = {name: cid for cid, name in cursor.fetchall()}

    teacher_subject_pairs = set()
    for row in df_teacher_subject.itertuples(index=False):
        teacher_name = row.teacher_name
        subject_name = row.subject_name
        if teacher_name not in teacher_map:
            raise ValueError(f"Unknown teacher in 'teacher_subject': {teacher_name}")
        if subject_name not in subject_map:
            raise ValueError(f"Unknown subject in 'teacher_subject': {subject_name}")
        pair = (teacher_map[teacher_name], subject_map[subject_name])
        teacher_subject_pairs.add(pair)

    for teacher_id, subject_id in teacher_subject_pairs:
        cursor.execute(
            "INSERT INTO teacher_subjects (teacher_id, subject_id) VALUES (%s, %s)",
            (teacher_id, subject_id),
        )

    class_subject_rows = []
    for row in grouped_class_subject.itertuples(index=False):
        class_name = row.class_name
        subject_name = row.subject_name
        hours = int(row.periods_per_week)
        if hours <= 0:
            raise ValueError(f"periods_per_week must be positive for {class_name} / {subject_name}")
        if class_name not in class_map:
            raise ValueError(f"Unknown class in 'subject_class_map': {class_name}")
        if subject_name not in subject_map:
            raise ValueError(f"Unknown subject in 'subject_class_map': {subject_name}")
        class_subject_rows.append((class_map[class_name], subject_map[subject_name], hours))

    for class_id, subject_id, hours in class_subject_rows:
        cursor.execute(
            "INSERT INTO class_subjects (class_id, subject_id, weekly_hours) VALUES (%s, %s, %s)",
            (class_id, subject_id, hours),
        )
    
    print(f"📊 DEBUG: Inserted {len(class_subject_rows)} class-subject mappings")
    
    conn.commit()
    print(f"💾 DEBUG: Database commit completed")
    conn.close()
    print(f"✅ Loaded input data into database from {input_path}")


class TimetableGenerator:
    """Robust CSP-based timetable generator with dynamic ID handling"""
    
    def __init__(self, connection=None):
        self.connection = connection
        self.cursor = None
        
        # Data structures
        self.classes = []
        self.subjects = {}
        self.teachers = []
        self.days = []
        self.slots = []
        self.teacher_subjects = defaultdict(list)
        self.class_subjects = []
        
        # CSP state
        self.assignments = {}  # (class_id, day_id, slot_id) -> (subject_id, teacher_id)
        self.teacher_schedule = defaultdict(set)  # teacher_id -> {(day_id, slot_id)}
        self.class_schedule = defaultdict(set)    # class_id -> {(day_id, slot_id)}
        self.remaining_hours = {}
        self.class_subject_teacher = {}  # (class_id, subject_id) -> teacher_id (NEW)
        self.class_teacher_subjects = defaultdict(set)  # (class_id, teacher_id) -> {subject_id} (NEW)
        # Use MySQL connection only
        try:
            print("🔄 Loading data from database...")
            
            if self.connection is None:
                self.connection = get_db_connection()
            self.cursor = self.connection.cursor(dictionary=True)
            print("🔍 DEBUG: Using MySQL connection for timetable generator")
            
            # Load basic data
            self.cursor.execute("SELECT class_id, class_name FROM classes ORDER BY class_id")
            self.classes = self.cursor.fetchall()
            
            self.cursor.execute("SELECT subject_id, subject_name FROM subjects ORDER BY subject_id")
            subject_rows = self.cursor.fetchall()
            self.subjects = {row['subject_id']: row['subject_name'] for row in subject_rows}
            
            self.cursor.execute("SELECT teacher_id, name, start_time, end_time FROM teachers ORDER BY teacher_id")
            self.teachers = self.cursor.fetchall()
            
            self.cursor.execute("SELECT day_id, day_name FROM days ORDER BY day_id")
            self.days = self.cursor.fetchall()
            
            self.cursor.execute("SELECT slot_id, start_time, end_time, is_break FROM time_slots ORDER BY slot_id")
            self.slots = self.cursor.fetchall()
            
            # Load relationships
            self.cursor.execute("SELECT teacher_id, subject_id FROM teacher_subjects")
            for row in self.cursor.fetchall():
                self.teacher_subjects[row['teacher_id']].append(row['subject_id'])
            
            self.cursor.execute("SELECT class_id, subject_id, weekly_hours FROM class_subjects")
            self.class_subjects = self.cursor.fetchall()
            
            # Initialize remaining hours
            self.remaining_hours = {}
            for row in self.class_subjects:
                c, s, h = row['class_id'], row['subject_id'], row['weekly_hours']
                self.remaining_hours[(c, s)] = int(h)
            
            print("DEBUG SUBJECTS:", self.subjects)
            print("DEBUG CLASSES:", self.classes)
            print("DEBUG TEACHERS:", self.teachers)
            print(f"✅ Loaded: {len(self.classes)} classes, {len(self.subjects)} subjects, {len(self.teachers)} teachers")
            
            if not self.subjects or not self.classes:
                raise Exception("Data not loaded properly")
                
        except Exception as e:
            print("❌ LOAD DATA ERROR:", str(e))
            raise
        
        # Check 2: Total required hours per class fits in schedule
        non_break_slots = len([s for s in self.slots if not s['is_break']])  # s['is_break'] is the break flag
        max_weekly_hours = len(self.days) * non_break_slots
        
        class_hours = defaultdict(int)
        for row in self.class_subjects:
            class_hours[row['class_id']] += int(row['weekly_hours'])
        
        for class_id, total_hours in class_hours.items():
            if total_hours > max_weekly_hours:
                raise Exception(f"❌ Class {class_id} requires {total_hours} hours, max available: {max_weekly_hours}")
        
        # Check 3: Teacher workload feasibility
        total_teaching_hours = sum(self.remaining_hours.values())
        total_teacher_capacity = len(self.teachers) * max_weekly_hours
        
        if total_teaching_hours > total_teacher_capacity:
            raise Exception(f"❌ Total required hours {total_teaching_hours} exceeds teacher capacity {total_teacher_capacity}")
        
        print("✅ Dataset feasibility validated")

    def get_subject_name(self, subject_id):
        """Get subject name by ID"""
        return self.subjects.get(subject_id, f"Subject_{subject_id}")

    def get_class_name(self, class_id):
        """Get class name by ID"""
        for cls in self.classes:
            if cls['class_id'] == class_id:
                return cls['class_name']
        return f"Class_{class_id}"

    def time_to_minutes(self, t):
        """Convert time string to minutes"""
        h, m = map(int, t.split(":"))
        return h * 60 + m
    
    def teacher_available(self, teacher, slot):
        """Check if teacher is available during this slot"""
        teacher_id = teacher['teacher_id']
        start_time = teacher['start_time']
        end_time = teacher['end_time']
        slot_start = slot['start_time']
        slot_end = slot['end_time']
        
        return (
            self.time_to_minutes(start_time) <= self.time_to_minutes(slot_start)
            and self.time_to_minutes(slot_end) <= self.time_to_minutes(end_time)
        )
    
    def is_consecutive_violation(self, teacher_id, day_id, slot_id):
        """Check if this would violate consecutive classes constraint"""
        occupied = [s for d, s in self.teacher_schedule[teacher_id] if d == day_id]
        occupied.append(slot_id)
        occupied.sort()
        
        consecutive = 1
        for i in range(1, len(occupied)):
            if occupied[i] == occupied[i-1] + 1:
                consecutive += 1
                if consecutive > 2:
                    return True
            else:
                consecutive = 1
        return False
    
    def subject_daily_limit_violation(self, class_id, subject_id, day_id):
        """
        Returns True if subject already appears twice for this class on given day.
        Prevents subject clustering and ensures even distribution.
        """
        subject_count = 0
        key = (class_id, day_id)
        
        # Count existing subject occurrences for this class on this day
        for (c, d, s), (sub_id, _) in self.assignments.items():
            if c == class_id and d == day_id and sub_id == subject_id:
                subject_count += 1
        
        return subject_count >= 2
    
    def get_eligible_teachers(self, subject_id, day_id, slot_id, class_id):
        """Get all eligible teachers for this subject-slot combination"""
        eligible = []
        slot = next(s for s in self.slots if s['slot_id'] == slot_id)
        
        # Check subject daily limit first
        if self.subject_daily_limit_violation(class_id, subject_id, day_id):
            return eligible
        
        for teacher in self.teachers:
            tid = teacher['teacher_id']
            
            # Check subject qualification
            if subject_id not in self.teacher_subjects[tid]:
                continue
            
            # Check class availability
            if (day_id, slot_id) in self.class_schedule[class_id]:
                continue
            
            # Check teacher availability
            if (day_id, slot_id) in self.teacher_schedule[tid]:
                continue
            
            # Check time window
            if not self.teacher_available(teacher, slot):
                continue
            
            # Check consecutive constraint
            if self.is_consecutive_violation(tid, day_id, slot_id):
                continue
            
            eligible.append(teacher)
        
        return eligible
    
        
    def solve_with_csp(self):
        """Hierarchical CSP solver: Day-level planning + Slot-level assignment"""
        print("🔄 Starting Hierarchical CSP timetable generation...")
        
        # Phase 1: Day-level planning - distribute subjects across days
        daily_plan = self.plan_daily_subject_distribution()
        if not daily_plan:
            print("❌ Failed to create daily subject distribution")
            return {
                "success": False,
                "reason": "Failed to create daily subject distribution",
                "details": ["Could not distribute subjects across days"]
            }
        
        # Phase 2: Slot-level assignment - assign teachers and time slots
        iterations = 0
        max_iterations = 10000
        
        # Create a copy of the daily plan for tracking
        remaining_daily_plan = {}
        for class_id, day_plan in daily_plan.items():
            remaining_daily_plan[class_id] = {}
            for day_id, subject_list in day_plan.items():
                remaining_daily_plan[class_id][day_id] = subject_list.copy()
        
        # Debug tracking
        unassigned_subjects = []
        failed_attempts = []
        
        while self.has_unassigned_slots() and iterations < max_iterations:
            iterations += 1
            
            # Select most constrained slot assignment
            assignment = self.select_most_constrained_slot_assignment(remaining_daily_plan)
            if not assignment:
                print("❌ No valid assignments remaining")
                return {
                    "success": False,
                    "reason": "No valid slot assignments available",
                    "details": failed_attempts + unassigned_subjects
                }
            
            class_id, day_id, slot_id, subject_id, teacher_id = assignment
            
            # Make assignment
            key = (class_id, day_id, slot_id)
            self.assignments[key] = (subject_id, teacher_id)
            self.class_schedule[class_id].add((day_id, slot_id))
            self.teacher_schedule[teacher_id].add((day_id, slot_id))
            self.remaining_hours[(class_id, subject_id)] -= 1
            
            # NEW: Record teacher assignment for class-subject mapping (Core Mapping Rule)
            class_subject_key = (class_id, subject_id)
            if class_subject_key not in self.class_subject_teacher:
                self.class_subject_teacher[class_subject_key] = teacher_id
            
            # NEW: Record class-teacher-subject mapping (Teacher cannot teach multiple subjects to same class)
            class_teacher_key = (class_id, teacher_id)
            self.class_teacher_subjects[class_teacher_key].add(subject_id)
            
            # Debug tracking
            if self.remaining_hours[(class_id, subject_id)] == 0:
                subject_name = self.get_subject_name(subject_id)
                class_name = self.get_class_name(class_id)
                print(f"✅ ASSIGNED: {subject_name} to {class_name} at {day_id}, slot {slot_id}")
            else:
                subject_name = self.get_subject_name(subject_id)
                class_name = self.get_class_name(class_id)
                print(f"🔄 PARTIAL: {subject_name} for {class_name} - {self.remaining_hours[(class_id, subject_id)]} remaining")
            
            # Remove from daily plan
            if subject_id in remaining_daily_plan[class_id][day_id]:
                remaining_daily_plan[class_id][day_id].remove(subject_id)
            
            # Progress tracking
            if iterations % 25 == 0:
                remaining = sum(self.remaining_hours.values())
                print(f"🔍 Progress: {len(self.assignments)} assigned, {remaining} hours remaining")
        
        if iterations >= max_iterations:
            print("❌ Maximum iterations reached")
            remaining = sum(self.remaining_hours.values())
            unassigned = []
            for (class_id, subject_id), hours in self.remaining_hours.items():
                if hours > 0:
                    subject_name = self.get_subject_name(subject_id)
                    class_name = self.get_class_name(class_id)
                    unassigned.append(f"{subject_name} needs {hours} periods in {class_name}")
            return {
                "success": False,
                "reason": "Maximum iterations reached",
                "details": unassigned
            }
        
        # Check if all required subject periods are assigned (allow free slots)
        if self.has_unassigned_slots():
            print("❌ Some required subject periods remain unassigned")
            remaining = sum(self.remaining_hours.values())
            unassigned = []
            for (class_id, subject_id), hours in self.remaining_hours.items():
                if hours > 0:
                    subject_name = self.get_subject_name(subject_id)
                    class_name = self.get_class_name(class_id)
                    unassigned.append(f"{subject_name} needs {hours} periods in {class_name}")
            return {
                "success": False,
                "reason": "Required subject periods remain unassigned",
                "details": unassigned
            }
        
        print("✅ CSP solution found!")
        return True
    
    def plan_daily_subject_distribution(self):
        """Phase 1: Distribute subjects across days with balance constraints"""
        print("📅 Phase 1: Planning daily subject distribution...")

        try:
            # DEBUG: Show class-subjects data
            print("DEBUG CLASS SUBJECTS:", dict(self.class_subjects) if hasattr(self.class_subjects, 'items') else self.class_subjects)
            print("DEBUG REMAINING HOURS:", dict(self.remaining_hours))

            # Initialize daily plan: {class_id: {day_id: [subject_id, count]}}
            daily_plan = {}
            for day in self.days:
                day_id = day['day_id']
                for class_row in self.classes:
                    class_id = class_row['class_id']
                    if class_id not in daily_plan:
                        daily_plan[class_id] = {}
                    daily_plan[class_id][day_id] = []

            # Group subjects by class
            class_subjects = defaultdict(list)
            for (c, s), hours in self.remaining_hours.items():
                for _ in range(hours):
                    class_subjects[c].append(s)

            print(f"DEBUG: Found {len(class_subjects)} classes with subjects")

            # Distribute subjects for each class
            for class_id, subject_list in class_subjects.items():
                print(f"Processing class: {class_id}, subjects: {subject_list}")
                if not self.distribute_subjects_for_class(class_id, subject_list, daily_plan[class_id]):
                    print(f"❌ Failed to distribute subjects for class {class_id}")
                    return None

            print("✅ Daily subject distribution planned")
            print(f"DEBUG DAILY PLAN: {daily_plan}")
            return daily_plan

        except Exception as e:
            print(f"❌ PHASE 1 ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def distribute_subjects_for_class(self, class_id, subject_list, class_daily_plan):
        """Distribute subjects across days for a single class"""
        # Count subjects
        subject_counts = defaultdict(int)
        for subject_id in subject_list:
            subject_counts[subject_id] += 1
        
        # Sort subjects by frequency (most frequent first)
        sorted_subjects = sorted(subject_counts.items(), key=lambda x: x[1], reverse=True)
        
        # Distribute each subject
        for subject_id, total_count in sorted_subjects:
            # Find best days for this subject
            best_days = self.find_best_days_for_subject(class_id, subject_id, total_count, class_daily_plan)
            
            if not best_days:
                print(f"❌ Cannot distribute subject {subject_id} for class {class_id}")
                return False
            
            # Assign subject to days
            for day_id, count in best_days:
                for _ in range(count):
                    class_daily_plan[day_id].append(subject_id)
        
        return True
    
    def find_best_days_for_subject(self, class_id, subject_id, total_count, current_plan):
        """Find optimal days to place subject sessions - max 1 per day per class"""
        day_scores = []
        
        for day_id, _ in self.days:
            # Count current subjects on this day
            current_load = len(current_plan[day_id])
            
            # Check if subject already exists on this day (NEW CONSTRAINT)
            subject_on_day = current_plan[day_id].count(subject_id)
            
            # Skip if subject already on this day (NEW: max 1 per day)
            if subject_on_day >= 1:
                continue
            
            # Calculate score (lower is better)
            # Prefer days with less load
            score = current_load * 2
            day_scores.append((day_id, score, 1))  # capacity is now 1 per day
        
        # Sort by score (best first)
        day_scores.sort(key=lambda x: x[1])
        
        # Distribute sessions across best days (1 per day max)
        remaining_sessions = total_count
        result = []
        
        for day_id, score, capacity in day_scores:
            if remaining_sessions <= 0:
                break
            
            sessions_to_assign = min(capacity, remaining_sessions)
            result.append((day_id, sessions_to_assign))
            remaining_sessions -= sessions_to_assign
        
        return result if remaining_sessions == 0 else None
    
    def has_unassigned_slots(self):
        """Check if there are still unassigned slots"""
        return sum(self.remaining_hours.values()) > 0
    
    def select_most_constrained_slot_assignment(self, daily_plan):
        """Select most constrained (class, day, slot, subject) combination"""
        best_assignment = None
        min_options = float('inf')
        
        # Iterate through daily plan
        for class_id, day_plan in daily_plan.items():
            for day_id, subject_list in day_plan.items():
                if not subject_list:
                    continue
                
                # Count remaining instances of each subject on this day
                subject_counts = defaultdict(int)
                for subject_id in subject_list:
                    subject_counts[subject_id] += 1
                
                for subject_id, count in subject_counts.items():
                    if count <= 0:
                        continue
                    
                    # Find valid slots for this (class, day, subject)
                    valid_assignments = self.get_valid_slot_assignments(class_id, day_id, subject_id)
                    
                    if len(valid_assignments) < min_options and len(valid_assignments) > 0:
                        min_options = len(valid_assignments)
                        best_assignment = (class_id, day_id, valid_assignments[0][0], subject_id, valid_assignments[0][1])
        
        return best_assignment
    
    def is_consecutive_subject_violation(self, class_id, day_id, slot_id, subject_id):
        """
        Check if assigning this subject would create consecutive subjects
        for the same class on the same day.
        """
        # Get all assigned slots for this class on this day
        class_day_slots = []
        for (c, d, s), (sub_id, _) in self.assignments.items():
            if c == class_id and d == day_id:
                class_day_slots.append((s, sub_id))
        
        # Add current slot to check
        class_day_slots.append((slot_id, subject_id))
        class_day_slots.sort()  # Sort by slot_id
        
        # Check for consecutive same subjects
        for i in range(1, len(class_day_slots)):
            prev_slot, prev_subject = class_day_slots[i-1]
            curr_slot, curr_subject = class_day_slots[i]
            
            # Check if slots are consecutive and subjects are the same
            if curr_slot == prev_slot + 1 and curr_subject == prev_subject:
                return True
        
        return False
    
    def get_valid_slot_assignments(self, class_id, day_id, subject_id):
        """Get valid (slot_id, teacher_id) combinations for this assignment"""
        valid_combinations = []
        
        for slot in self.slots:
            slot_id, _, _, is_break = slot
            if is_break:
                continue
            
            # Check if slot is available for this class
            if (day_id, slot_id) in self.class_schedule[class_id]:
                continue
            
            # NEW: Check if this would create consecutive subjects for same class
            if self.is_consecutive_subject_violation(class_id, day_id, slot_id, subject_id):
                continue
            
            # Get eligible teachers for this subject
            eligible_teachers = self.get_eligible_teachers_for_slot(subject_id, day_id, slot_id, class_id)
            
            for teacher in eligible_teachers:
                valid_combinations.append((slot_id, teacher[0]))
        
        return valid_combinations
    
    def get_eligible_teachers_for_slot(self, subject_id, day_id, slot_id, class_id):
        """Get eligible teachers for specific slot (reuses existing logic)"""
        eligible = []
        slot = next(s for s in self.slots if s[0] == slot_id)
        
        for teacher in self.teachers:
            tid = teacher[0]
            
            # Check subject qualification
            if subject_id not in self.teacher_subjects[tid]:
                continue
            
            # Check teacher availability
            if (day_id, slot_id) in self.teacher_schedule[tid]:
                continue
            
            # Check time window
            if not self.teacher_available(teacher, slot):
                continue
            
            # Check consecutive constraint
            if self.is_consecutive_violation(tid, day_id, slot_id):
                continue
            
            # NEW: Core Mapping Rule - exactly one teacher per subject per class
            class_subject_key = (class_id, subject_id)
            if class_subject_key in self.class_subject_teacher:
                # If teacher already assigned for this class-subject, only allow that teacher
                if self.class_subject_teacher[class_subject_key] != tid:
                    continue
            # If no teacher assigned yet, this teacher can be the first one
            
            # NEW: Teacher cannot teach multiple subjects to same class
            class_teacher_key = (class_id, tid)
            if class_teacher_key in self.class_teacher_subjects:
                # If this teacher already teaches another subject to this class
                if subject_id not in self.class_teacher_subjects[class_teacher_key]:
                    continue  # This teacher teaches different subject to same class - not allowed
            
            eligible.append(teacher)
        
        return eligible
    
    def verify_solution(self):
        """Verify all constraints are satisfied"""
        print("🔍 Verifying solution...")
        
        # Check 1: All subject hours satisfied
        for (c, s), hours in self.remaining_hours.items():
            if hours != 0:
                print(f"❌ Class {c} subject {s} has {hours} hours remaining")
                return False
        
        # Check 2: No teacher double-booking
        for tid, schedule in self.teacher_schedule.items():
            seen = set()
            for day_id, slot_id in schedule:
                if (day_id, slot_id) in seen:
                    print(f"❌ Teacher {tid} double-booked")
                    return False
                seen.add((day_id, slot_id))
        
        # Check 3: No class double-booking
        for cid, schedule in self.class_schedule.items():
            seen = set()
            for day_id, slot_id in schedule:
                if (day_id, slot_id) in seen:
                    print(f"❌ Class {cid} double-booked")
                    return False
                seen.add((day_id, slot_id))
        
        # Check 4: Consecutive classes constraint
        for tid, schedule in self.teacher_schedule.items():
            for day_id in range(1, len(self.days) + 1):
                day_slots = [s for d, s in schedule if d == day_id]
                day_slots.sort()
                
                consecutive = 1
                for i in range(1, len(day_slots)):
                    if day_slots[i] == day_slots[i-1] + 1:
                        consecutive += 1
                        if consecutive > 2:
                            print(f"❌ Teacher {tid} has >2 consecutive classes on day {day_id}")
                            return False
                    else:
                        consecutive = 1
        
        # Check 5: Subject distribution constraint (NEW: max 1 per day per class)
        for class_id, _ in self.classes:
            for day_id, _ in self.days:
                subject_counts = defaultdict(int)
                for (c, d, s), (sub_id, _) in self.assignments.items():
                    if c == class_id and d == day_id:
                        subject_counts[sub_id] += 1
                
                for subject_id, count in subject_counts.items():
                    if count > 1:  # NEW: max 1 per day per class
                        print(f"❌ Class {class_id} has subject {subject_id} appearing {count} times on day {day_id}")
                        return False
        
        # Check 6: Consecutive subjects constraint (NEW)
        for class_id, _ in self.classes:
            for day_id, _ in self.days:
                class_day_slots = []
                for (c, d, s), (sub_id, _) in self.assignments.items():
                    if c == class_id and d == day_id:
                        class_day_slots.append((s, sub_id))
                
                class_day_slots.sort()  # Sort by slot_id
                
                # Check for consecutive same subjects
                for i in range(1, len(class_day_slots)):
                    prev_slot, prev_subject = class_day_slots[i-1]
                    curr_slot, curr_subject = class_day_slots[i]
                    
                    # Check if slots are consecutive and subjects are the same
                    if curr_slot == prev_slot + 1 and curr_subject == prev_subject:
                        print(f"❌ Class {class_id} has consecutive {curr_subject} on day {day_id}")
                        return False
        
        # Check 7: Core Mapping Rule - exactly one teacher per subject per class (NEW)
        class_subject_teachers = defaultdict(set)
        for (c, d, s), (sub_id, teacher_id) in self.assignments.items():
            class_subject_teachers[(c, sub_id)].add(teacher_id)
        
        for (class_id, subject_id), teachers in class_subject_teachers.items():
            if len(teachers) > 1:
                print(f"❌ Class {class_id} subject {subject_id} has multiple teachers: {teachers}")
                return False
        
        # Check 8: Teacher cannot teach multiple subjects to same class (NEW)
        class_teacher_subjects = defaultdict(set)
        for (c, d, s), (sub_id, teacher_id) in self.assignments.items():
            class_teacher_subjects[(c, teacher_id)].add(sub_id)
        
        for (class_id, teacher_id), subjects in class_teacher_subjects.items():
            if len(subjects) > 1:
                print(f"❌ Teacher {teacher_id} teaches multiple subjects to class {class_id}: {subjects}")
                return False
        
        print("✅ Solution verification passed")
        return True
    
    def save_timetable(self):
        """Save generated timetable to database"""
        print("💾 Saving timetable to database...")
        
        # Clear existing timetable
        self.cursor.execute("DELETE FROM timetable")
        
        # Insert ALL slots including FREE ones
        for class_id in self.classes:
            class_id = class_id[0]  # Get class_id from tuple
            for day_id, _ in self.days:
                day_id = day_id[0]  # Get day_id from tuple
                for slot in self.slots:
                    slot_id = slot[0]  # Get slot_id from tuple
                    _, _, is_break = slot
                    
                    # Check if this slot has an assignment
                    key = (class_id, day_id, slot_id)
                    if key in self.assignments:
                        subject_id, teacher_id = self.assignments[key]
                        self.cursor.execute(
                            "INSERT INTO timetable (class_id, day_id, slot_id, subject_id, teacher_id) VALUES (%s, %s, %s, %s, %s)",
                            (class_id, day_id, slot_id, subject_id, teacher_id)
                        )
                        print(f"💾 INSERT: Class {class_id}, Day {day_id}, Slot {slot_id} → Subject {subject_id}, Teacher {teacher_id}")
                    else:
                        # Insert FREE slot (NULL values for subject/teacher)
                        self.cursor.execute(
                            "INSERT INTO timetable (class_id, day_id, slot_id, subject_id, teacher_id) VALUES (%s, %s, %s, %s, %s)",
                            (class_id, day_id, slot_id, None, None)
                        )
                        print(f"💾 INSERT: Class {class_id}, Day {day_id}, Slot {slot_id} → FREE")
        
        self.connection.commit()
        print("✅ Timetable saved to database")
    
    def generate(self):
        """Main generation method"""
        try:
            start_time = time.time()
            
            # Data already loaded in __init__, proceed to solve
            print("🔄 Starting timetable generation...")
            
            # Solve
            result = self.solve_with_csp()
            if result.get("success", False):
                # Use internal verification instead of external validator for now
                if self.verify_solution():
                    self.save_to_database()
                    
                    elapsed = time.time() - start_time
                    print(f"✅ Timetable generated successfully in {elapsed:.2f}s")
                    print(f"📊 Total assignments: {len(self.assignments)}")
                    return True
                else:
                    raise Exception("❌ Solution verification failed")
            else:
                # Return detailed error information instead of just False
                error_details = result.get("details", [])
                print(f"❌ TIMETABLE GENERATION FAILED")
                print(f"🔍 REASON: {result.get('reason', 'Unknown error')}")
                if error_details:
                    print("🔍 DETAILS:")
                    for detail in error_details:
                        print(f"  - {detail}")
                return result
                
        except Exception as e:
            import traceback
            error_msg = str(e)
            print(f"❌ GENERATION ERROR: {error_msg}")
            traceback.print_exc()
            return {
                "success": False,
                "reason": error_msg,
                "error_type": type(e).__name__,
                "traceback": traceback.format_exc()
            }
        finally:
            if self.connection:
                self.connection.close()


if __name__ == "__main__":
    import sys

    input_arg = sys.argv[1] if len(sys.argv) > 1 else None

    if input_arg:
        import init_db

        try:
            load_input_to_database(input_arg)
        except Exception as e:
            print(f"❌ Failed to load input data: {e}")
            raise SystemExit(1)
    else:
        print("ℹ️ No input file provided, using existing database data")

    generator = TimetableGenerator()
    generator.generate()


