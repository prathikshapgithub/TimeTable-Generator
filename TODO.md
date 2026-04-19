# TODO List for Updating Sample Data and Enforcing Consecutive Classes Rule

- [ ] Update days in insert_sample_data.py to Mon-Sat (6 days total, no Sunday)
- [ ] Add 3 more teachers (David, Eve, Frank) with varied availability times in insert_sample_data.py
- [ ] Add 2 more subjects (Biology, Computer Science) in insert_sample_data.py
- [ ] Add 2 more classes (CSE-C, CSE-D) in insert_sample_data.py
- [ ] Update teacher_subjects in insert_sample_data.py to assign 2+ subjects to each teacher
- [ ] Update class_subjects in insert_sample_data.py to increase weekly hours to 6 per subject per class
- [ ] Add is_consecutive_violation helper function in timetable_generator.py
- [ ] Modify generation logic in timetable_generator.py to filter eligible_teachers for consecutive classes rule
- [ ] Run insert_sample_data.py to update DB
- [ ] Run timetable_generator.py to regenerate timetable
- [ ] Test the app to verify full coverage and no >2 consecutive classes
