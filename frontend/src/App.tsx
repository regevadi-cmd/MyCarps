import { NavLink, Route, Routes } from "react-router-dom";
import { useEffect, useState } from "react";
import Play from "./pages/Play";
import Analyze from "./pages/Analyze";
import Learn from "./pages/Learn";
import { clsx } from "clsx";

const navItems = [
  { to: "/", label: "Play" },
  { to: "/analyze", label: "Analyze" },
  { to: "/learn", label: "Learn" }
];

export default function App() {
  const [dark, setDark] = useState(() => localStorage.getItem("theme") !== "light");

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("theme", dark ? "dark" : "light");
  }, [dark]);

  return (
    <div className="min-h-screen text-slate-100">
      <header className="mx-auto flex w-full max-w-6xl items-center justify-between px-6 py-6">
        <div>
          <p className="text-xs uppercase tracking-[0.4em] text-emerald-200">Craps Lab</p>
          <h1 className="text-2xl font-semibold">Simulator + Strategy Studio</h1>
        </div>
        <div className="flex items-center gap-3">
          <nav className="hidden items-center gap-4 md:flex">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  clsx(
                    "rounded-full px-4 py-2 text-sm font-semibold transition",
                    isActive ? "bg-white/10" : "text-slate-300 hover:text-white"
                  )
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
          <button
            className="btn btn-secondary"
            onClick={() => setDark((value) => !value)}
          >
            {dark ? "Dark" : "Light"} Mode
          </button>
        </div>
      </header>

      <main className="mx-auto w-full max-w-6xl px-6 pb-16">
        <Routes>
          <Route path="/" element={<Play />} />
          <Route path="/analyze" element={<Analyze />} />
          <Route path="/learn" element={<Learn />} />
        </Routes>
      </main>
    </div>
  );
}
