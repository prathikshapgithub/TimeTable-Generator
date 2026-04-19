import TimetableHelp from "../components/TimetableHelp";
import Navbar from "../components/Navbar";
import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";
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
  "Thursday","Friday","Saturday"
];

const times = [
  "08:00 - 09:00",
  "09:00 - 10:00",
  "10:00 - 11:00",
  "11:00 - 12:00",
  "12:00 - 13:00",
  "13:00 - 14:00",
  "14:00 - 15:00"
];

function Timetable() {

  const navigate = useNavigate();

  const [data, setData] = useState({});
  const [showModal, setShowModal] = useState(false);
  const [selectedDay, setSelectedDay] = useState(null);
  const [selectedTime, setSelectedTime] = useState(null);
  const [showDropdown, setShowDropdown] = useState(false);
  const [openSlider, setOpenSlider] = useState(false);
  const [modalData, setModalData] = useState({
    subject: '',
    description: '',
    selectedDays: [],
    startTime: '',
    endTime: '',
    color: 'bg-blue-500'
  });

  const tableRef = useRef();
  const dropdownRef = useRef();

  /* STATE for selected class */
  const [classes, setClasses] = useState([]);
  const [selectedClass, setSelectedClass] = useState(null);

  /* LOAD CLASSES FROM API */
  useEffect(() => {
    fetch('http://localhost:5000/api/classes')
      .then(res => res.json())
      .then(classesData => {
        console.log('📋 Classes loaded:', classesData);
        setClasses(classesData);
        // Set default class if available
        if (classesData.length > 0) {
          const savedClassId = localStorage.getItem('selectedClassId');
          const defaultClass = savedClassId 
            ? classesData.find(c => c.id == savedClassId) || classesData[0]
            : classesData[0];
          setSelectedClass(defaultClass);
        }
      })
      .catch(err => console.error('Error loading classes:', err));
  }, []);

  /* LOAD TIMETABLE WHEN CLASS CHANGES */
  useEffect(() => {
    const loadTimetable = async () => {
      if (!selectedClass || !selectedClass.name) {
        console.log('⏳ Waiting for class selection...');
        return;
      }

      console.log('📅 Loading timetable for class:', selectedClass.name);

      try {
        const res = await fetch(`http://localhost:5000/api/timetable/${encodeURIComponent(selectedClass.name)}`);

        if (!res.ok) {
          throw new Error(`HTTP error! status: ${res.status}`);
        }

        const timetableData = await res.json();
        console.log('📅 Timetable loaded:', timetableData);
        setData(timetableData);
      } catch (err) {
        console.error('❌ Error loading timetable:', err);
        setData({}); // Clear data on error
      }
    };

    loadTimetable();
  }, [selectedClass]);

  /* SAVE DATA TO BACKUP */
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
    const sampleData = {
      "Monday-09:00 - 10:00": { subject: "Mathematics", color: "bg-green-500" },
      "Tuesday-09:00 - 10:00": { subject: "Physics", color: "bg-blue-500" },
      "Wednesday-10:00 - 11:00": { subject: "Chemistry", color: "bg-red-500" },
      "Thursday-11:00 - 12:00": { subject: "Biology", color: "bg-purple-500" },
      "Friday-09:00 - 10:00": { subject: "English", color: "bg-yellow-500" },
      "Saturday-10:00 - 11:00": { subject: "Computer Science", color: "bg-indigo-500" },
    };
    setData(sampleData);
    console.log('Sample data loaded:', sampleData);
  };

  const clearAll = () => {
    setData({});
    console.log('All data cleared');
  };

  const openModal = (day = null, time = null) => {
    setSelectedDay(day);
    setSelectedTime(time);
    setModalData({
      subject: '',
      description: '',
      selectedDays: day ? [day] : [],
      startTime: time ? time.split(' - ')[0] : '',
      endTime: time ? time.split(' - ')[1] : '',
      color: 'bg-blue-500'
    });
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setModalData({
      subject: '',
      description: '',
      selectedDays: [],
      startTime: '',
      endTime: '',
      color: 'bg-blue-500'
    });
  };

  const saveSlot = () => {
    if (!modalData.subject.trim()) {
      alert('Please enter a subject name');
      return;
    }

    if (modalData.selectedDays.length === 0) {
      alert('Please select at least one day');
      return;
    }

    const updated = { ...data };
    
    modalData.selectedDays.forEach(day => {
      const timeSlot = `${modalData.startTime} - ${modalData.endTime}`;
      const key = `${day}-${timeSlot}`;
      updated[key] = {
        subject: modalData.subject,
        description: modalData.description,
        color: modalData.color
      };
    });

    setData(updated);
    closeModal();
    console.log('Slot added successfully:', updated);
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
      Description: value.description || '',
    }));

    const ws = XLSX.utils.json_to_sheet(rows);
    const wb = XLSX.utils.book_new();

    XLSX.utils.book_append_sheet(wb, ws, "Timetable");
    XLSX.writeFile(wb, "timetable.xlsx");

    setShowDropdown(false);
  };

  const updateModalData = (field, value) => {
    setModalData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const toggleDaySelection = (day) => {
    setModalData(prev => ({
      ...prev,
      selectedDays: prev.selectedDays.includes(day)
        ? prev.selectedDays.filter(d => d !== day)
        : [...prev.selectedDays, day]
    }));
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
        <div className="flex justify-between items-center gap-3 mb-8 relative" ref={dropdownRef}>
          {/* Class Selector */}
          <div className="flex items-center gap-2">
            <label className="text-sm font-medium text-gray-700 dark:text-gray-300">Class:</label>
            <select
              value={selectedClass?.id || ''}
              onChange={(e) => {
                const selected = classes.find(c => c.id == e.target.value);
                if (selected) {
                  setSelectedClass(selected);
                  localStorage.setItem('selectedClassId', selected.id);
                  console.log('📋 Selected class:', selected);
                }
              }}
              className="px-4 py-2 rounded-xl border border-black/20 dark:border-white/20 bg-white dark:bg-black text-black dark:text-white focus:outline-none focus:ring-2 focus:ring-black/20"
            >
              {classes.length === 0 && (
                <option value="">Loading classes...</option>
              )}
              {classes.map(c => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>

          <div className="flex gap-3">
          <button
            onClick={() => openModal()}
            className="flex items-center gap-2 bg-white text-black px-5 py-2 rounded-xl shadow hover:shadow-lg transition-all duration-200"
          >
            <Plus size={18}/> Add Slot
          </button>

          <button 
            onClick={loadSample}
            className="flex items-center gap-2 bg-white text-black px-5 py-2 rounded-xl shadow hover:shadow-lg transition-all duration-200"
          >
            <Upload size={18}/> Load Sample
          </button>

          <button 
            onClick={clearAll}
            className="flex items-center gap-2 bg-white text-black px-5 py-2 rounded-xl shadow hover:shadow-lg transition-all duration-200"
          >
            <Trash2 size={18}/> Clear All
          </button>

          <div className="relative">
            <button
              onClick={() => setShowDropdown(!showDropdown)}
              className="flex items-center gap-2 bg-white text-black px-5 py-2 rounded-xl shadow hover:shadow-lg transition-all duration-200"
            >
              <Download size={18}/> Download
            </button>

            {showDropdown && (
              <div className="absolute right-0 mt-2 bg-white dark:bg-black rounded-xl w-56 border border-gray-600 z-[999] shadow-xl">
                <button onClick={downloadPDF} className="flex items-center gap-2 w-full px-4 py-3 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors">
                  <FileDown size={16}/> Download PDF
                </button>
                <button onClick={downloadJSON} className="flex items-center gap-2 w-full px-4 py-3 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors">
                  <FileJson size={16}/> Download JSON
                </button>
                <button onClick={downloadExcel} className="flex items-center gap-2 w-full px-4 py-3 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors">
                  <FileSpreadsheet size={16}/> Download Excel
                </button>
              </div>
            )}
          </div>
          </div> {/* Close flex gap-3 buttons group */}
        </div>

        {/* TIMETABLE - CLEAN GRID STRUCTURE */}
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

            <div 
              className="timetable-grid"
              style={{
                display: 'grid',
                gridTemplateColumns: '120px repeat(6, 1fr)',
                gap: '8px',
                fontSize: '14px'
              }}
            >
              {/* Header Row */}
              <div className="font-semibold p-3 text-center border-r border-b border-gray-300 dark:border-gray-600">
                Time
              </div>
              {days.map(day => (
                <div key={day} className="font-semibold p-3 text-center border-r border-b border-gray-300 dark:border-gray-600">
                  {day}
                </div>
              ))}
              
              {/* Time Slot Rows */}
              {times.map(time => (
                <div key={time} className="contents">
                  {/* Time Label */}
                  <div className="font-medium p-3 text-center border-r border-gray-300 dark:border-gray-600 bg-gray-50 dark:bg-gray-800">
                    {time}
                  </div>
                  
                  {/* Day Cells */}
                  {days.map(day => {
                    const key = `${day}-${time}`;

                    return (
                      <Droppable droppableId={key} key={key}>
                        {(provided) => (
                          <div
                            ref={provided.innerRef}
                            {...provided.droppableProps}
                            className="border border-dashed border-gray-300 dark:border-gray-600 p-2 min-h-[80px] flex items-center justify-center hover:bg-gray-50 dark:hover:bg-gray-900 transition-colors"
                            style={{
                              overflow: 'hidden'
                            }}
                          >
                            {data[key] ? (
                              <Draggable draggableId={key} index={0}>
                                {(provided) => (
                                  <div
                                    ref={provided.innerRef}
                                    {...provided.draggableProps}
                                    {...provided.dragHandleProps}
                                    className={`w-full p-3 rounded-xl text-white text-xs font-medium cursor-move hover:scale-105 transition-transform ${data[key].color}`}
                                  >
                                    <div className="font-semibold">{data[key].subject}</div>
                                    {data[key].description && (
                                      <div className="text-xs opacity-90 mt-1">{data[key].description}</div>
                                    )}
                                  </div>
                                )}
                              </Draggable>
                            ) : (
                              <span
                                onClick={() => openModal(day, time)}
                                className="cursor-pointer text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 text-xs transition-colors"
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

      {/* MODAL - FIXED BLACK SCREEN BUG */}
      {showModal && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-60 flex items-center justify-center z-[1000]"
          onClick={closeModal}
        >
          <div 
            className="bg-white dark:bg-black rounded-xl p-6 w-[500px] max-h-[90vh] overflow-y-auto shadow-2xl border border-black/10 dark:border-white/10"
            onClick={(e) => e.stopPropagation()}
          >
            <h3 className="text-xl font-bold mb-6">Add New Time Slot</h3>
            
            {/* Subject */}
            <div className="mb-4">
              <label className="block text-sm font-medium mb-2">Subject *</label>
              <input
                type="text"
                placeholder="Enter subject name"
                value={modalData.subject}
                onChange={(e) => updateModalData('subject', e.target.value)}
                className="w-full px-4 py-2 rounded-lg border border-black/20 dark:border-white/20 bg-white dark:bg-black focus:outline-none focus:ring-2 focus:ring-black/20"
              />
            </div>

            {/* Description */}
            <div className="mb-4">
              <label className="block text-sm font-medium mb-2">Description</label>
              <textarea
                placeholder="Enter description (optional)"
                value={modalData.description}
                onChange={(e) => updateModalData('description', e.target.value)}
                rows="3"
                className="w-full px-4 py-2 rounded-lg border border-black/20 dark:border-white/20 bg-white dark:bg-black focus:outline-none focus:ring-2 focus:ring-black/20 resize-none"
              />
            </div>

            {/* Days Selection */}
            <div className="mb-4">
              <label className="block text-sm font-medium mb-2">Days *</label>
              <div className="grid grid-cols-2 gap-2">
                <label className="flex items-center gap-2 text-sm">
                  <input
                    type="checkbox"
                    checked={modalData.selectedDays.length === days.length}
                    onChange={(e) => {
                      if (e.target.checked) {
                        updateModalData('selectedDays', [...days]);
                      } else {
                        updateModalData('selectedDays', []);
                      }
                    }}
                    className="rounded border-black/20 dark:border-white/20"
                  />
                  All Days
                </label>
                {days.map(day => (
                  <label key={day} className="flex items-center gap-2 text-sm">
                    <input
                      type="checkbox"
                      checked={modalData.selectedDays.includes(day)}
                      onChange={() => toggleDaySelection(day)}
                      className="rounded border-black/20 dark:border-white/20"
                    />
                    {day}
                  </label>
                ))}
              </div>
            </div>

            {/* Time Selection */}
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div>
                <label className="block text-sm font-medium mb-2">Start Time *</label>
                <select
                  value={modalData.startTime}
                  onChange={(e) => updateModalData('startTime', e.target.value)}
                  className="w-full px-4 py-2 rounded-lg border border-black/20 dark:border-white/20 bg-white dark:bg-black focus:outline-none focus:ring-2 focus:ring-black/20"
                >
                  <option value="">Select time</option>
                  {['08:00', '09:00', '10:00', '11:00', '12:00', '13:00', '14:00'].map(time => (
                    <option key={time} value={time}>{time}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium mb-2">End Time *</label>
                <select
                  value={modalData.endTime}
                  onChange={(e) => updateModalData('endTime', e.target.value)}
                  className="w-full px-4 py-2 rounded-lg border border-black/20 dark:border-white/20 bg-white dark:bg-black focus:outline-none focus:ring-2 focus:ring-black/20"
                >
                  <option value="">Select time</option>
                  {['09:00', '10:00', '11:00', '12:00', '13:00', '14:00', '15:00'].map(time => (
                    <option key={time} value={time}>{time}</option>
                  ))}
                </select>
              </div>
            </div>

            {/* Color Picker */}
            <div className="mb-6">
              <label className="block text-sm font-medium mb-2">Color</label>
              <div className="flex gap-2 flex-wrap">
                {[
                  "bg-green-500", "bg-blue-500", "bg-red-500", 
                  "bg-yellow-500", "bg-purple-500", "bg-pink-500",
                  "bg-indigo-500", "bg-teal-500"
                ].map(color => (
                  <button
                    key={color}
                    onClick={() => updateModalData('color', color)}
                    className={`w-8 h-8 rounded-lg ${color} border-2 ${
                      modalData.color === color ? 'border-black dark:border-white' : 'border-transparent hover:border-black/50'
                    } transition-colors`}
                  />
                ))}
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex gap-3">
              <button
                onClick={closeModal}
                className="flex-1 px-4 py-2 rounded-lg border border-black/20 dark:border-white/20 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={saveSlot}
                className="flex-1 px-4 py-2 rounded-lg bg-black text-white dark:bg-white dark:text-black hover:bg-gray-800 dark:hover:bg-gray-200 transition-colors"
              >
                Add Slot
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default Timetable;
