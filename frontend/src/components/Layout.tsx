import { Outlet, NavLink } from "react-router-dom";
import { Shield } from "lucide-react";

const navItems = [
  { to: "/", label: "Overview" },
  { to: "/demo", label: "Live Demo" },
  { to: "/compare", label: "Compare" },
  { to: "/experiments", label: "Experiments" },
];

export default function Layout() {
  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      <nav className="border-b border-gray-800 bg-gray-900/80 backdrop-blur sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6 flex items-center gap-8 h-14">
          <NavLink to="/" className="flex items-center gap-2 font-bold text-white">
            <Shield className="w-5 h-5 text-indigo-400" />
            <span>SAFE</span>
          </NavLink>
          <div className="flex gap-1 ml-4">
            {navItems.map(({ to, label }) => (
              <NavLink
                key={to}
                to={to}
                end={to === "/"}
                className={({ isActive }) =>
                  `px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-indigo-600 text-white"
                      : "text-gray-400 hover:text-white hover:bg-gray-800"
                  }`
                }
              >
                {label}
              </NavLink>
            ))}
          </div>
        </div>
      </nav>
      <main className="max-w-6xl mx-auto px-6 py-8">
        <Outlet />
      </main>
    </div>
  );
}
