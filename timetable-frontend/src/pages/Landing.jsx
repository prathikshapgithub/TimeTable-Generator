import { useNavigate } from "react-router-dom";
import { useState } from "react";
import Navbar from "../components/Navbar";

function Landing() {
  const navigate = useNavigate();

  const [mouse, setMouse] = useState({ x: 0, y: 0 });

  const previewSlots = [
    { day: "Mon", subject: "Mathematics" },
    { day: "Tue", subject: "Physics" },
    { day: "Wed", subject: "Chemistry" },
    { day: "Thu", subject: "Biology" },
  ];

  return (
    <div
      onMouseMove={(e) => setMouse({ x: e.clientX, y: e.clientY })}
      className="
      min-h-screen
      bg-[#f5f5f5] text-black
      dark:bg-black dark:text-white
      relative overflow-hidden
      transition-colors duration-300
      "
    >
      {/* GRID BACKGROUND */}
      <div className="absolute inset-0 z-0 animate-gridMove">

        {/* LIGHT MODE GRID */}
        <div
          className="absolute inset-0 dark:hidden"
          style={{
            backgroundImage:
              "linear-gradient(rgba(0,0,0,0.06) 2px, transparent 2px), linear-gradient(90deg, rgba(0,0,0,0.06) 2px, transparent 2px)",
            backgroundSize: "40px 40px",
          }}
        />

        {/* DARK MODE GRID */}
        <div
          className="absolute inset-0 hidden dark:block"
          style={{
            backgroundImage:
              "linear-gradient(rgba(255,255,255,0.15) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.15) 2px, transparent 2px)",
            backgroundSize: "40px 40px",
          }}
        />

        {/* LIGHT MODE BUBBLE EFFECT */}
        <div
          className="absolute inset-0 pointer-events-none dark:hidden"
          style={{
            backgroundImage:
              "linear-gradient(rgba(0,0,0,0.12) 2px, transparent 2px), linear-gradient(90deg, rgba(0,0,0,0.12) 2px, transparent 2px)",
            backgroundSize: "40px 40px",
            maskImage: `radial-gradient(
              300px circle at ${mouse.x}px ${mouse.y}px,
              black 0%,
              rgba(0,0,0,0.35) 45%,
              transparent 75%
            )`,
            WebkitMaskImage: `radial-gradient(
              300px circle at ${mouse.x}px ${mouse.y}px,
              black 0%,
              rgba(0,0,0,0.35) 45%,
              transparent 75%
            )`,
            transition: "mask-image 0.15s ease-out",
          }}
        />

        {/* DARK MODE BUBBLE EFFECT */}
        <div
          className="absolute inset-0 pointer-events-none hidden dark:block"
          style={{
            backgroundImage:
              "linear-gradient(rgba(255,255,255,0.22) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.22) 2px, transparent 2px)",
            backgroundSize: "40px 40px",
            maskImage: `radial-gradient(
              300px circle at ${mouse.x}px ${mouse.y}px,
              black 0%,
              rgba(0,0,0,0.4) 45%,
              transparent 75%
            )`,
            WebkitMaskImage: `radial-gradient(
              300px circle at ${mouse.x}px ${mouse.y}px,
              black 0%,
              rgba(0,0,0,0.4) 45%,
              transparent 75%
            )`,
            transition: "mask-image 0.15s ease-out",
          }}
        />
      </div>

      <Navbar />

      {/* PAGE CONTENT */}
      <div className="relative z-10 max-w-7xl mx-auto px-6 pt-24">

        <div className="grid md:grid-cols-2 gap-16 items-start">

          {/* LEFT */}
          <div>

            <h1 className="text-6xl font-extrabold leading-tight">
              Smart <span className="text-gray-500 dark:text-gray-300">
                Timetable Generator
              </span>
            </h1>

            <p className="mt-6 text-xl text-gray-600 dark:text-gray-400 max-w-xl">
              Create your perfect schedule with our free timetable generator online.
            </p>

            <h2 className="text-4xl font-bold mt-16 mb-4">
              Live Timetable Preview
            </h2>

            <p className="text-gray-600 dark:text-gray-400 mb-8">
              Instantly generate smart schedules with drag & drop support.
            </p>

            <button
              onClick={() => navigate("/login")}
              className="
              px-8 py-3 rounded-xl
              bg-black text-white
              dark:bg-white dark:text-black
              font-semibold hover:scale-105 transition
              "
            >
              Start Building →
            </button>

            {/* RIGHT */}
            <div className="absolute top-32 right-24">

              <div
                className="
                w-80
                bg-[#8e8e93] dark:bg-[#8e8e93]/40
                border border-black/10 dark:border-white/10
                rounded-xl p-4 space-y-3
                "
              >
                {previewSlots.map((slot, i) => (
                  <div
                    key={i}
                    className="
                    flex justify-between items-center
                    bg-[#f7f7f7] dark:bg-black/60
                    rounded-lg px-4 py-3
                    border border-black/10 dark:border-white/10
                    "
                  >
                    <span className="font-semibold">{slot.day}</span>
                    <span className="text-gray-700 dark:text-gray-300">
                      {slot.subject}
                    </span>
                  </div>
                ))}
              </div>

            </div>

          </div>

        </div>

      </div>
    </div>
  );
}

export default Landing;