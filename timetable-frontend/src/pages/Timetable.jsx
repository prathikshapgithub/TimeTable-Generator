import TimetableHelp from "../components/TimetableHelp";
import Navbar from "../components/Navbar";
import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom"; // ⭐ FIX 1
import AddSlotModal from "../components/AddSlotModal";
import jsPDF from "jspdf";
import html2canvas from "html2canvas";
import * as XLSX from "xlsx";

import {
  Plus,
  Download,
  Trash2,
  Upload,
  FileJson,
  FileDown,
  FileSpreadsheet
} from "lucide-react";

import {
  DragDropContext,
  Droppable,
  Draggable,
} from "@hello-pangea/dnd";

const days = [
  "Monday","Tuesday","Wednesday",
  "Thursday","Friday","Saturday","Sunday"
];

const times = [
  "09:00 - 10:00",
  "10:00 - 11:00",
  "11:00 - 12:00"
];

function Timetable() {

  const navigate = useNavigate(); // ⭐ FIX 2

  const [data, setData] = useState({});
  const [showModal, setShowModal] = useState(false);
  const [selectedDay, setSelectedDay] = useState(null);
  const [selectedTime, setSelectedTime] = useState(null);
  const [showDropdown, setShowDropdown] = useState(false);
  const [openSlider, setOpenSlider] = useState(false);

  const tableRef = useRef();
  const dropdownRef = useRef();

  /* LOAD DATA */
  useEffect(() => {
    const saved = localStorage.getItem("timetable");
    if (saved) setData(JSON.parse(saved));
  }, []);

  useEffect(() => {
    localStorage.setItem("timetable", JSON.stringify(data));
  }, [data]);

  /* CLOSE DROPDOWN */
  useEffect(() => {
    const handleClick = (e) => {
      if (dropdownRef.current &&
          !dropdownRef.current.contains(e.target)) {
        setShowDropdown(false);
      }
    };
    document.addEventListener("mousedown", handleClick);
    return () =>
      document.removeEventListener("mousedown", handleClick);
  }, []);

  /* DRAG DROP */
  const onDragEnd = (result) => {
    if (!result.destination) return;

    const updated = { ...data };
    updated[result.destination.droppableId] =
      updated[result.draggableId];
    delete updated[result.draggableId];

    setData(updated);
  };

  const loadSample = () => {
    setData({
      "Monday-09:00 - 10:00": { subject: "Math", color: "bg-green-500" },
      "Tuesday-09:00 - 10:00": { subject: "Physics", color: "bg-blue-500" },
      "Wednesday-10:00 - 11:00": { subject: "Chemistry", color: "bg-red-500" },
    });
  };

  const clearAll = () => setData({});

  const saveSlot = (slot) => {
    const key = `${selectedDay}-${selectedTime}`;
    setData({ ...data, [key]: slot });
    setShowModal(false);
  };

  const downloadPDF = async () => {
    const canvas = await html2canvas(tableRef.current);
    const imgData = canvas.toDataURL("image/png");

    const pdf = new jsPDF("landscape");
    pdf.addImage(imgData, "PNG", 10, 10, 280, 150);
    pdf.save("timetable.pdf");

    setShowDropdown(false);
  };

  const downloadJSON = () => {
    const blob = new Blob(
      [JSON.stringify(data, null, 2)],
      { type: "application/json" }
    );

    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "timetable.json";
    a.click();

    setShowDropdown(false);
  };

  const downloadExcel = () => {
    const rows = Object.entries(data).map(([key, value]) => ({
      Slot: key,
      Subject: value.subject,
    }));

    const ws = XLSX.utils.json_to_sheet(rows);
    const wb = XLSX.utils.book_new();

    XLSX.utils.book_append_sheet(wb, ws, "Timetable");
    XLSX.writeFile(wb, "timetable.xlsx");

    setShowDropdown(false);
  };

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
      <Navbar
        showControls={true}
        onMenuClick={() => setOpenSlider(!openSlider)}
      />

      {/* RIGHT MENU */}
      <div
        className={`fixed top-0 right-0 h-full w-72
        bg-white dark:bg-black
        border-l border-black/10 dark:border-white/10
        z-40 transform transition-transform duration-300
        ${openSlider ? "translate-x-0" : "translate-x-full"}
        `}
      >
        <div className="p-6 pt-24 space-y-4">

          <h2 className="text-xl font-bold mb-4">Menu</h2>

          <button
            onClick={() => navigate("/home")}
            className="w-full text-left px-4 py-3 rounded-lg bg-black text-white dark:bg-white dark:text-black"
          >
            Home
          </button>

          <button
            onClick={() => navigate("/timetable")}
            className="w-full text-left px-4 py-3 rounded-lg bg-black text-white dark:bg-white dark:text-black"
          >
            Customize Timetable
          </button>

          <button
            onClick={() => {
              localStorage.removeItem("user");
              navigate("/");
            }}
            className="w-full text-left px-4 py-3 rounded-lg border border-black/20 dark:border-white/20 hover:bg-black hover:text-white dark:hover:bg-white dark:hover:text-black transition"
          >
            Logout
          </button>

        </div>
      </div>

      {/* CONTENT */}
      <div className="relative z-10 max-w-7xl mx-auto p-8">

        {/* ACTION BUTTONS */}
        <div className="flex justify-end gap-3 mb-8 relative" ref={dropdownRef}>
          <button
            onClick={() => {
              setSelectedDay("Monday");
              setSelectedTime("09:00 - 10:00");
              setShowModal(true);
            }}
            className="flex items-center gap-2 bg-white text-black px-5 py-2 rounded-xl shadow"
          >
            <Plus size={18}/> Add Slot
          </button>

          <button onClick={loadSample}
            className="flex items-center gap-2 bg-white text-black px-5 py-2 rounded-xl shadow">
            <Upload size={18}/> Load Sample
          </button>

          <button onClick={clearAll}
            className="flex items-center gap-2 bg-white text-black px-5 py-2 rounded-xl shadow">
            <Trash2 size={18}/> Clear All
          </button>

          <div className="relative">
            <button
              onClick={() => setShowDropdown(!showDropdown)}
              className="flex items-center gap-2 bg-white text-black px-5 py-2 rounded-xl shadow"
            >
              <Download size={18}/> Download
            </button>

            {showDropdown && (
              <div className="absolute right-0 mt-2 bg-white dark:bg-black rounded-xl w-56 border border-gray-600 z-[999]">
                <button onClick={downloadPDF} className="flex items-center gap-2 w-full px-4 py-3 hover:bg-gray-100 dark:hover:bg-gray-800">
                  <FileDown size={16}/> Download PDF
                </button>
                <button onClick={downloadJSON} className="flex items-center gap-2 w-full px-4 py-3 hover:bg-gray-100 dark:hover:bg-gray-800">
                  <FileJson size={16}/> Download JSON
                </button>
                <button onClick={downloadExcel} className="flex items-center gap-2 w-full px-4 py-3 hover:bg-gray-100 dark:hover:bg-gray-800">
                  <FileSpreadsheet size={16}/> Download Excel
                </button>
              </div>
            )}
          </div>
        </div>

        {/* TIMETABLE */}
        <DragDropContext onDragEnd={onDragEnd}>
          <div
            ref={tableRef}
            className="rounded-2xl p-8 border border-black/10 dark:border-white/10"
            style={{
              background:
                "radial-gradient(circle at center, #b3b3b32f 0%, #9a9a9a29 40%, #7f7f7f5f 100%)",
            }}
          >
            <h2 className="text-2xl font-bold mb-8">Weekly Schedule</h2>

            <div className="grid grid-cols-8 gap-4">
              <div>Time</div>
              {days.map(d => <div key={d}>{d}</div>)}

              {times.map(time => (
                <div key={time} className="contents">
                  <div>{time}</div>

                  {days.map(day => {
                    const key = `${day}-${time}`;

                    return (
                      <Droppable droppableId={key} key={key}>
                        {(provided) => (
                          <div
                            ref={provided.innerRef}
                            {...provided.droppableProps}
                            className="border border-dashed rounded-xl p-4 min-h-[90px] flex items-center justify-center"
                          >
                            {data[key] ? (
                              <Draggable draggableId={key} index={0}>
                                {(provided) => (
                                  <div
                                    ref={provided.innerRef}
                                    {...provided.draggableProps}
                                    {...provided.dragHandleProps}
                                    className={`w-full p-3 rounded-xl text-black ${data[key].color}`}
                                  >
                                    {data[key].subject}
                                  </div>
                                )}
                              </Draggable>
                            ) : (
                              <span
                                onClick={() => {
                                  setSelectedDay(day);
                                  setSelectedTime(time);
                                  setShowModal(true);
                                }}
                                className="cursor-pointer text-gray-500"
                              >
                                + Add
                              </span>
                            )}
                            {provided.placeholder}
                          </div>
                        )}
                      </Droppable>
                    );
                  })}
                </div>
              ))}
            </div>
          </div>
        </DragDropContext>

        <TimetableHelp />
      </div>

      {showModal && (
        <AddSlotModal close={() => setShowModal(false)} save={saveSlot}/>
      )}
    </div>
  );
}

export default Timetable;