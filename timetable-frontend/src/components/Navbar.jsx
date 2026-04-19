import { Link } from "react-router-dom";
import { Moon, Sun, Menu } from "lucide-react";
import { useState, useEffect } from "react";

function Navbar({ onMenuClick, showControls = false }) {

  // ===== DARK MODE DEFAULT =====
  const [dark, setDark] = useState(
    localStorage.getItem("theme")
      ? localStorage.getItem("theme") === "dark"
      : true
  );

  useEffect(() => {
    if (dark) {
      document.documentElement.classList.add("dark");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.classList.remove("dark");
      localStorage.setItem("theme", "light");
    }
  }, [dark]);

  return (
    <nav
      className="
      sticky top-0 z-50
      w-full px-6 py-4
      flex items-center justify-between
      bg-white/80 dark:bg-black/80
      backdrop-blur-md
      border-b border-black/10 dark:border-white/10
      transition-colors duration-300
      "
    >
      {/* ===== LOGO ===== */}
      <Link
        to="/home"
        className="flex items-center gap-3 text-xl font-bold"
      >
        <div
          className="
          w-10 h-10
          flex items-center justify-center
          rounded-xl
          bg-white text-black
          dark:bg-black dark:text-white
          border border-black/10 dark:border-white/20
          "
        >
          ✓
        </div>

        <span className="text-black dark:text-white">
          EDU{" "}
          <span className="text-gray-500 dark:text-gray-300">
            TIMETABLE
          </span>
        </span>
      </Link>

      {/* ===== RIGHT SIDE ===== */}
      <div className="flex items-center gap-3">

        {/* MENU BUTTON */}
        {showControls && (
          <button
            onClick={onMenuClick}
            className="
            p-2 rounded-lg
            hover:bg-black/10
            dark:hover:bg-white/10
            transition
            "
          >
            <Menu size={22} />
          </button>
        )}

        {/* DARK MODE BUTTON */}
        <button
          onClick={() => setDark(!dark)}
          className="
          p-2 rounded-lg
          bg-black text-white
          dark:bg-white dark:text-black
          hover:opacity-90 transition
          "
        >
          {dark ? <Sun size={18} /> : <Moon size={18} />}
        </button>

      </div>
    </nav>
  );
}

export default Navbar;