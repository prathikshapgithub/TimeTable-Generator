import { useNavigate } from "react-router-dom";
import { useState, useEffect } from "react";
import { Moon, Sun, Menu, Plus, Trash2 } from "lucide-react";

function Home() {
  const navigate = useNavigate();

  const [mode, setMode] = useState("form");
  const [dark, setDark] = useState(
    localStorage.getItem("theme")
      ? localStorage.getItem("theme") === "dark"
      : true
  );

  const [openSlider, setOpenSlider] = useState(false);
  const [loading, setLoading] = useState(false);
  const [file, setFile] = useState(null);

  // Form data states
  const [subjectClassMap, setSubjectClassMap] = useState([
    { class_name: '', subject_name: '', periods_per_week: '' }
  ]);
  const [teacherSubjectMap, setTeacherSubjectMap] = useState([
    { teacher_name: '', subject_name: '', login_time: '', logout_time: '' }
  ]);
  const [daysConfig, setDaysConfig] = useState([
    { day_name: 'Monday', start_time: '09:00', end_time: '17:00', periods_per_day: 8 }
  ]);

  const daysOfWeek = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  const commonSubjects = ['Mathematics', 'Physics', 'Chemistry', 'Biology', 'Computer Science', 'English', 'Economics', 'History', 'Geography'];

  useEffect(() => {
    if (dark) {
      document.documentElement.classList.add("dark");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.classList.remove("dark");
      localStorage.setItem("theme", "light");
    }
  }, [dark]);

  const handleLogout = () => {
    localStorage.removeItem("user");
    navigate("/");
  };

  // Excel upload handler (unchanged)
  const handleUpload = async () => {
    if (!file) {
      alert("Please select a file.");
      return;
    }

    setLoading(true);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('http://localhost:5000/api/upload', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();

      if (response.ok) {
        alert('Timetable generated successfully!');
        navigate('/timetable');
      } else {
        alert(`Error: ${result.error}`);
      }
    } catch (error) {
      alert(`Upload failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  // Form submission handler
  const handleFormSubmit = async (e) => {
    e.preventDefault();
    
    // Validation
    const validSubjectClass = subjectClassMap.filter(row => 
      row.class_name && row.subject_name && row.periods_per_week
    );
    
    const validTeacherSubject = teacherSubjectMap.filter(row => 
      row.teacher_name && row.subject_name
    );
    
    const validDaysConfig = daysConfig.filter(row => 
      row.day_name && row.start_time && row.end_time && row.periods_per_day
    );

    if (validSubjectClass.length === 0 || validTeacherSubject.length === 0 || validDaysConfig.length === 0) {
      alert('Please fill in at least one complete row in each section.');
      return;
    }

    // Check for duplicate teachers with different subjects
    const teacherSubjects = {};
    for (const row of validTeacherSubject) {
      if (teacherSubjects[row.teacher_name] && teacherSubjects[row.teacher_name] !== row.subject_name) {
        alert(`Teacher ${row.teacher_name} cannot teach multiple subjects.`);
        return;
      }
      teacherSubjects[row.teacher_name] = row.subject_name;
    }

    // Check for duplicate days
    const dayNames = validDaysConfig.map(row => row.day_name);
    if (dayNames.length !== new Set(dayNames).size) {
      alert('Duplicate days are not allowed.');
      return;
    }

    setLoading(true);

    try {
      const formData = {
        subject_class_map: validSubjectClass,
        teacher_subject: validTeacherSubject,
        days_config: validDaysConfig
      };

      const response = await fetch('http://localhost:5000/api/generate-from-form', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      const result = await response.json();

      if (response.ok) {
        console.log('✅ Form submission successful');
        alert('Timetable generated successfully from form data!');
        
        // Navigate to timetable page
        navigate('/timetable');
      } else {
        console.error('❌ Form submission failed:', result.error);
        alert(`Error: ${result.error}`);
      }
    } catch (error) {
      alert(`Form submission failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  // Dynamic row handlers
  const addSubjectClassRow = () => {
    setSubjectClassMap([...subjectClassMap, { class_name: '', subject_name: '', periods_per_week: '' }]);
  };

  const removeSubjectClassRow = (index) => {
    setSubjectClassMap(subjectClassMap.filter((_, i) => i !== index));
  };

  const updateSubjectClassRow = (index, field, value) => {
    const updated = [...subjectClassMap];
    updated[index][field] = value;
    setSubjectClassMap(updated);
  };

  const addTeacherSubjectRow = () => {
    setTeacherSubjectMap([...teacherSubjectMap, { teacher_name: '', subject_name: '', login_time: '', logout_time: '' }]);
  };

  const removeTeacherSubjectRow = (index) => {
    setTeacherSubjectMap(teacherSubjectMap.filter((_, i) => i !== index));
  };

  const updateTeacherSubjectRow = (index, field, value) => {
    const updated = [...teacherSubjectMap];
    updated[index][field] = value;
    setTeacherSubjectMap(updated);
  };

  const addDaysConfigRow = () => {
    const availableDays = daysOfWeek.filter(day => 
      !daysConfig.some(row => row.day_name === day)
    );
    if (availableDays.length > 0) {
      // Get the first day's time values to auto-fill
      const firstDay = daysConfig[0];
      const newDay = {
        day_name: availableDays[0],
        start_time: firstDay ? firstDay.start_time : '09:00',
        end_time: firstDay ? firstDay.end_time : '17:00',
        periods_per_day: firstDay ? firstDay.periods_per_day : 8
      };
      setDaysConfig([...daysConfig, newDay]);
    } else {
      alert('All days have been added.');
    }
  };

  const removeDaysConfigRow = (index) => {
    setDaysConfig(daysConfig.filter((_, i) => i !== index));
  };

  const updateDaysConfigRow = (index, field, value) => {
    const updated = [...daysConfig];
    updated[index][field] = value;
    setDaysConfig(updated);
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-black text-white">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-white border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-lg font-semibold">Processing...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#f5f5f5] dark:bg-black text-black dark:text-white relative overflow-hidden">

      {/* GRID BACKGROUND */}
      <div className="absolute inset-0 z-0 animate-gridMove">
        <div
          className="absolute inset-0 dark:hidden"
          style={{
            backgroundImage:
              "linear-gradient(rgba(0,0,0,0.06) 2px, transparent 2px), linear-gradient(90deg, rgba(0,0,0,0.06) 2px, transparent 2px)",
            backgroundSize: "40px 40px",
          }}
        />
        <div
          className="absolute inset-0 hidden dark:block"
          style={{
            backgroundImage:
              "linear-gradient(rgba(255,255,255,0.15) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.15) 2px, transparent 2px)",
            backgroundSize: "40px 40px",
          }}
        />
      </div>

      {/* NAVBAR */}
      <nav className="sticky top-0 z-50 w-full px-6 py-4 flex items-center justify-between bg-white/80 dark:bg-black/80 backdrop-blur-md border-b border-black/10 dark:border-white/10">

        <div
          className="flex items-center gap-3 text-xl font-bold cursor-pointer"
          onClick={() => navigate("/home")}
        >
          <div className="w-10 h-10 flex items-center justify-center rounded-xl bg-white text-black dark:bg-black dark:text-white border border-black/10 dark:border-white/20">
            ✓
          </div>

          <span>
            EDU <span className="text-gray-500 dark:text-gray-300">TIMETABLE</span>
          </span>
        </div>

        <div className="flex items-center gap-4">

          <button
            onClick={() => setOpenSlider(!openSlider)}
            className="p-2 rounded-lg hover:bg-black/10 dark:hover:bg-white/10 transition"
          >
            <Menu size={22} />
          </button>

          <button
            onClick={() => setDark(!dark)}
            className="p-2 rounded-lg bg-black text-white dark:bg-white dark:text-black"
          >
            {dark ? <Sun size={18} /> : <Moon size={18} />}
          </button>

        </div>
      </nav>

      {/* RIGHT SLIDER */}
      <div
        className={`fixed top-0 right-0 h-full w-72 bg-white dark:bg-black border-l border-black/10 dark:border-white/10 z-40 transform transition-transform duration-300 ${
          openSlider ? "translate-x-0" : "translate-x-full"
        }`}
      >
        <div className="p-6 pt-24 space-y-4">

          <h2 className="text-xl font-bold mb-4">Menu</h2>

          <button onClick={() => navigate("/home")} className="w-full text-left px-4 py-3 rounded-lg bg-black text-white dark:bg-white dark:text-black">
            Home
          </button>

          <button onClick={() => navigate("/timetable")} className="w-full text-left px-4 py-3 rounded-lg bg-black text-white dark:bg-white dark:text-black">
            View Timetable
          </button>

          <button
            onClick={handleLogout}
            className="w-full text-left px-4 py-3 rounded-lg border border-black/20 dark:border-white/20 hover:bg-black hover:text-white dark:hover:bg-white dark:hover:text-black transition"
          >
            Logout
          </button>

        </div>
      </div>

      {/* MAIN CONTENT */}
      <div className="relative z-10 max-w-6xl mx-auto px-6 pt-16 pb-16">

        <h1 className="text-5xl font-extrabold text-center mb-10">
          Timetable Generator
        </h1>

        {/* TEXTURED GREY BOX */}
        <div
          className="border border-black/10 dark:border-white/10 rounded-3xl p-8"
          style={{
            background:
              "radial-gradient(circle at center, #b3b3b3c6 0%, #9a9a9aa9 40%, #7f7f7fe2 100%)",
          }}
        >

          {/* TOGGLE */}
          <div className="flex justify-center mb-8">
            <button
              onClick={() => setMode("form")}
              className={`px-6 py-2 rounded-l-xl ${
                mode === "form"
                  ? "bg-black text-white dark:bg-white dark:text-black"
                  : "bg-white dark:bg-black"
              }`}
            >
              Fill Form
            </button>

            <button
              onClick={() => setMode("upload")}
              className={`px-6 py-2 rounded-r-xl ${
                mode === "upload"
                  ? "bg-black text-white dark:bg-white dark:text-black"
                  : "bg-white dark:bg-black"
              }`}
            >
              Upload Excel
            </button>
          </div>

          {/* FORM */}
          {mode === "form" && (
            <form onSubmit={handleFormSubmit} className="space-y-8">

              {/* 1. CLASS-SUBJECT MAPPING */}
              <div>
                <h3 className="text-xl font-bold mb-2">Class Details</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                  Enter which subjects are taught for each class and how many times per week
                </p>
                <div className="space-y-3">
                  {subjectClassMap.map((row, index) => (
                    <div key={index} className="flex gap-3 items-center">
                      <input
                        type="text"
                        placeholder="Class (e.g., BCA 1A)"
                        value={row.class_name}
                        onChange={(e) => updateSubjectClassRow(index, 'class_name', e.target.value)}
                        className="flex-1 px-3 py-2 rounded-lg border bg-white dark:bg-black"
                      />
                      <input
                        type="text"
                        placeholder="Subject"
                        value={row.subject_name}
                        onChange={(e) => updateSubjectClassRow(index, 'subject_name', e.target.value)}
                        className="flex-1 px-3 py-2 rounded-lg border bg-white dark:bg-black"
                      />
                      <input
                        type="number"
                        placeholder="Number of Classes per Week"
                        value={row.periods_per_week}
                        onChange={(e) => updateSubjectClassRow(index, 'periods_per_week', e.target.value)}
                        className="w-40 px-3 py-2 rounded-lg border bg-white dark:bg-black"
                        min="1"
                      />
                      {subjectClassMap.length > 1 && (
                        <button
                          type="button"
                          onClick={() => removeSubjectClassRow(index)}
                          className="p-2 rounded-lg bg-red-500 text-white hover:bg-red-600"
                        >
                          <Trash2 size={16} />
                        </button>
                      )}
                    </div>
                  ))}
                  <button
                    type="button"
                    onClick={addSubjectClassRow}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-black text-white dark:bg-white dark:text-black hover:scale-105 transition"
                  >
                    <Plus size={16} /> Add Class Subject
                  </button>
                </div>
              </div>

              <div className="border-t border-black/20 dark:border-white/20 pt-8"></div>

              {/* 2. TEACHER-SUBJECT MAPPING */}
              <div>
                <h3 className="text-xl font-bold mb-2">Teacher Details</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                  Each teacher can teach only one subject
                </p>
                <div className="space-y-3">
                  {teacherSubjectMap.map((row, index) => (
                    <div key={index} className="flex gap-3 items-center">
                      <input
                        type="text"
                        placeholder="Teacher Name"
                        value={row.teacher_name}
                        onChange={(e) => updateTeacherSubjectRow(index, 'teacher_name', e.target.value)}
                        className="flex-1 px-3 py-2 rounded-lg border bg-white dark:bg-black"
                      />
                      <input
                        type="text"
                        placeholder="Subject Taught"
                        value={row.subject_name}
                        onChange={(e) => updateTeacherSubjectRow(index, 'subject_name', e.target.value)}
                        className="flex-1 px-3 py-2 rounded-lg border bg-white dark:bg-black"
                      />
                      <input
                        type="time"
                        value={row.login_time}
                        onChange={(e) => updateTeacherSubjectRow(index, 'login_time', e.target.value)}
                        className="px-3 py-2 rounded-lg border bg-white dark:bg-black"
                      />
                      <input
                        type="time"
                        value={row.logout_time}
                        onChange={(e) => updateTeacherSubjectRow(index, 'logout_time', e.target.value)}
                        className="px-3 py-2 rounded-lg border bg-white dark:bg-black"
                      />
                      {teacherSubjectMap.length > 1 && (
                        <button
                          type="button"
                          onClick={() => removeTeacherSubjectRow(index)}
                          className="p-2 rounded-lg bg-red-500 text-white hover:bg-red-600"
                        >
                          <Trash2 size={16} />
                        </button>
                      )}
                    </div>
                  ))}
                  <button
                    type="button"
                    onClick={addTeacherSubjectRow}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-black text-white dark:bg-white dark:text-black hover:scale-105 transition"
                  >
                    <Plus size={16} /> Add Teacher
                  </button>
                </div>
              </div>

              <div className="border-t border-black/20 dark:border-white/20 pt-8"></div>

              {/* 3. DAYS CONFIGURATION */}
              <div>
                <h3 className="text-xl font-bold mb-2">Working Days & Timings</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                  Set working days and daily timetable duration
                </p>
                <div className="space-y-3">
                  {daysConfig.map((row, index) => (
                    <div key={index} className="flex gap-3 items-center">
                      <select
                        value={row.day_name}
                        onChange={(e) => updateDaysConfigRow(index, 'day_name', e.target.value)}
                        className="flex-1 px-3 py-2 rounded-lg border bg-white dark:bg-black"
                      >
                        {daysOfWeek.map(day => (
                          <option key={day} value={day} disabled={daysConfig.some(r => r.day_name === day && r !== row)}>
                            {day}
                          </option>
                        ))}
                      </select>
                      <input
                        type="time"
                        value={row.start_time}
                        onChange={(e) => updateDaysConfigRow(index, 'start_time', e.target.value)}
                        className="px-3 py-2 rounded-lg border bg-white dark:bg-black"
                      />
                      <input
                        type="time"
                        value={row.end_time}
                        onChange={(e) => updateDaysConfigRow(index, 'end_time', e.target.value)}
                        className="px-3 py-2 rounded-lg border bg-white dark:bg-black"
                      />
                      <input
                        type="number"
                        placeholder="Periods per Day"
                        value={row.periods_per_day}
                        onChange={(e) => updateDaysConfigRow(index, 'periods_per_day', e.target.value)}
                        className="w-32 px-3 py-2 rounded-lg border bg-white dark:bg-black"
                        min="1"
                        max="12"
                      />
                      {daysConfig.length > 1 && (
                        <button
                          type="button"
                          onClick={() => removeDaysConfigRow(index)}
                          className="p-2 rounded-lg bg-red-500 text-white hover:bg-red-600"
                        >
                          <Trash2 size={16} />
                        </button>
                      )}
                    </div>
                  ))}
                  <button
                    type="button"
                    onClick={addDaysConfigRow}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-black text-white dark:bg-white dark:text-black hover:scale-105 transition"
                  >
                    <Plus size={16} /> Add Working Day
                  </button>
                </div>
              </div>

              <button type="submit" className="w-full py-3 rounded-lg bg-black text-white dark:bg-white dark:text-black font-semibold hover:scale-105 transition">
                Create Timetable
              </button>

            </form>
          )}

          {/* UPLOAD */}
          {mode === "upload" && (
            <div className="text-center space-y-4">

              <input
                type="file"
                accept=".csv, application/vnd.ms-excel, application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                onChange={(e) => setFile(e.target.files[0])}
              />

              <button
                onClick={handleUpload}
                className="px-6 py-3 rounded-lg bg-black text-white dark:bg-white dark:text-black font-semibold hover:scale-105 transition"
              >
                Upload & Generate
              </button>

            </div>
          )}

        </div>

      </div>
    </div>
  );
}

export default Home;
