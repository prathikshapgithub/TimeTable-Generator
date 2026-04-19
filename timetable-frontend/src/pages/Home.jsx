import { useNavigate } from "react-router-dom";
import { useState, useEffect } from "react";
import { Moon, Sun, Menu } from "lucide-react";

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

  const [teacherName, setTeacherName] = useState("");
  const [designation, setDesignation] = useState("");
  const [selectedSubjects, setSelectedSubjects] = useState([]);

  useEffect(() => {
    if (dark) {
      document.documentElement.classList.add("dark");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.classList.remove("dark");
      localStorage.setItem("theme", "light");
    }
  }, [dark]);

  const subjectsList = [
    "Mathematics",
    "Physics",
    "Chemistry",
    "Biology",
    "Computer Science",
    "English",
    "Economics",
  ];

  const handleLogout = () => {
    localStorage.removeItem("user");
    navigate("/");
  };

  const handleSubjectChange = (subject) => {
    if (selectedSubjects.includes(subject)) {
      setSelectedSubjects(selectedSubjects.filter((s) => s !== subject));
    } else {
      setSelectedSubjects([...selectedSubjects, subject]);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!teacherName || !designation || selectedSubjects.length < 3) {
      alert("Please fill all fields and select at least 3 subjects.");
      return;
    }

    setLoading(true);

    setTimeout(() => {
      localStorage.setItem(
        "teacherData",
        JSON.stringify({
          teacherName,
          designation,
          subjects: selectedSubjects,
        })
      );

      setLoading(false);
      alert("Form submitted successfully!");
    }, 2000);
  };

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
        // Navigate to timetable page after successful upload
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
            Customize Timetable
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
      <div className="relative z-10 max-w-4xl mx-auto px-6 pt-16 pb-16">

        <h1 className="text-5xl font-extrabold text-center mb-10">
          Teacher Dashboard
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
            <form onSubmit={handleSubmit} className="space-y-6">

              <input
                type="text"
                placeholder="Teacher Name"
                value={teacherName}
                onChange={(e) => setTeacherName(e.target.value)}
                className="w-full px-4 py-2 rounded-lg border bg-white dark:bg-black"
              />

              <select
                value={designation}
                onChange={(e) => setDesignation(e.target.value)}
                className="w-full px-4 py-2 rounded-lg border bg-white dark:bg-black"
              >
                <option value="">Select Designation</option>
                <option>Professor</option>
                <option>Assistant Professor</option>
                <option>New Faculty</option>
              </select>

              <div className="grid grid-cols-2 gap-3">
                {subjectsList.map((subject) => (
                  <label key={subject} className="flex gap-2">
                    <input
                      type="checkbox"
                      checked={selectedSubjects.includes(subject)}
                      onChange={() => handleSubjectChange(subject)}
                    />
                    {subject}
                  </label>
                ))}
              </div>

              <button className="w-full py-3 rounded-lg bg-black text-white dark:bg-white dark:text-black">
                Submit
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
                Upload & Submit
              </button>

            </div>
          )}

        </div>

      </div>
    </div>
  );
}

export default Home;