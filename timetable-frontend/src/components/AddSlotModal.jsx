import { useState } from "react";

const colors = [
  "bg-red-500","bg-orange-500","bg-yellow-500","bg-green-500",
  "bg-teal-500","bg-blue-500","bg-indigo-500","bg-pink-500",
  "bg-rose-500","bg-lime-500","bg-emerald-500","bg-violet-500",
  "bg-purple-500","bg-fuchsia-500","bg-cyan-500","bg-amber-500"
];

const daysList = [
  "All Days",
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday"
];

function AddSlotModal({ close, save }) {

  const [subject,setSubject] = useState("");
  const [description,setDescription] = useState("");
  const [start,setStart] = useState("");
  const [end,setEnd] = useState("");
  const [selectedDays,setSelectedDays] = useState([]);
  const [color,setColor] = useState("bg-blue-500");

  const toggleDay = (d) => {

    if (d === "All Days") {
      if (selectedDays.includes("All Days")) {
        setSelectedDays([]);
      } else {
        setSelectedDays(daysList.slice(1));
      }
      return;
    }

    if(selectedDays.includes(d))
      setSelectedDays(selectedDays.filter(x=>x!==d));
    else
      setSelectedDays([...selectedDays,d]);
  };

  const submit = () => {
    if(!subject || !start || !end) return;
    save({subject,description,start,end,days:selectedDays,color});
    close();
  };

  return (
    <div
      onClick={close}
      className="
      fixed inset-0 z-[100]
      flex items-center justify-center
      bg-black/60 backdrop-blur-sm
      "
    >

      {/* POPUP */}
      <div
        onClick={(e)=>e.stopPropagation()}
        className="
        w-[620px] max-w-[92vw]
        bg-black text-white
        rounded-xl
        p-6
        border border-white/10
        shadow-2xl
        animate-fadeIn
        "
      >

        <h2 className="text-2xl font-bold mb-5 text-red-600">
          Add New Time Slot
        </h2>

        {/* SUBJECT */}
        <label className="font-medium">Subject *</label>
        <input
          value={subject}
          onChange={e=>setSubject(e.target.value)}
          placeholder="e.g. Mathematics"
          className="
          w-full mt-2 mb-4
          bg-black border border-white/20
          p-2.5 rounded-lg
          text-white
          focus:outline-none focus:border-blue-500
          "
        />

        {/* DESCRIPTION */}
        <label className="font-medium">Description</label>
        <textarea
          value={description}
          onChange={e=>setDescription(e.target.value)}
          className="
          w-full mt-2 mb-4 h-20
          bg-black border border-white/20
          p-2.5 rounded-lg
          text-white
          "
        />

        {/* DAYS */}
        <label className="font-medium">Days *</label>
        <div className="flex flex-wrap gap-3 mt-2 mb-4 text-sm">
          {daysList.map(d=>(
            <label key={d} className="flex items-center gap-1 cursor-pointer">
              <input
                type="checkbox"
                checked={
                  d === "All Days"
                    ? selectedDays.length === 7
                    : selectedDays.includes(d)
                }
                onChange={()=>toggleDay(d)}
                className="accent-blue-500"
              />
              {d}
            </label>
          ))}
        </div>

        {/* TIME */}
        <div className="grid grid-cols-2 gap-4 mb-4">

          <input
            type="time"
            onChange={e=>setStart(e.target.value)}
            className="
            bg-black border border-white/20
            p-2.5 rounded-lg text-white
            [color-scheme:dark]
            "
          />

          <input
            type="time"
            onChange={e=>setEnd(e.target.value)}
            className="
            bg-black border border-white/20
            p-2.5 rounded-lg text-white
            [color-scheme:dark]
            "
          />

        </div>

        {/* COLORS */}
        <label className="font-medium">Color</label>
        <div className="flex flex-wrap gap-2 mt-2 mb-6">
          {colors.map(c=>(
            <div
              key={c}
              onClick={()=>setColor(c)}
              className={`w-8 h-8 rounded-full cursor-pointer ${c}
              ${color===c ? "ring-2 ring-white" : ""}`}
            />
          ))}
        </div>

        {/* BUTTONS */}
        <div className="flex justify-end gap-3">

          <button
            onClick={close}
            className="
            px-4 py-2 rounded-lg
            border border-white/30
            hover:bg-white/10
            "
          >
            Cancel
          </button>

          <button
            onClick={submit}
            className="
            px-5 py-2 rounded-lg
            bg-red-600 hover:bg-red-700
            font-semibold
            "
          >
            Add Slot
          </button>

        </div>

      </div>
    </div>
  );
}

export default AddSlotModal;