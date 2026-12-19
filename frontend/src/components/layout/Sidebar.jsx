import {
  GitBranch,
  LayoutDashboard,
  Code2,
  GitCompare,
  Network,
  ShieldAlert,
  FlaskConical,
  Sparkles,
  ArrowLeft,
  LogOut,
  LogIn,
  User,
  Lock,
  History,
} from "lucide-react";

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { PUBLIC_MODE } from "../../services/api";

// Workspace navigation items
const navigation = [
  {
    id: "overview",
    label: "Overview",
    icon: LayoutDashboard,
  },
  {
    id: "analyze",
    label: "Analyze Code",
    icon: Code2,
  },
  {
    id: "changes",
    label: "Git Changes",
    icon: GitCompare,
  },
  {
    id: "graph",
    label: "Impact Graph",
    icon: Network,
  },
  {
    id: "risk",
    label: "Risk Center",
    icon: ShieldAlert,
  },
  {
    id: "testing",
    label: "Testing",
    icon: FlaskConical,
  },
  {
    id: "insights",
    label: "AI Insights",
    icon: Sparkles,
  },
  {
    id: "history",
    label: "Analysis History",
    icon: History,
  },
];

export default function Sidebar({
  activeSection,
  setActiveSection,
}) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [loggingOut, setLoggingOut] = useState(false);

  const isGuest = PUBLIC_MODE && !user;

  // Get registered user's name
  const displayName =
    user?.user_metadata?.full_name ||
    user?.email?.split("@")[0] ||
    "Guest User";

  // Generate avatar initials
  const initials = displayName
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((word) => word[0])
    .join("")
    .toUpperCase();

  // Terminate authentication session
  async function handleLogout() {
    if (loggingOut) return;

    setLoggingOut(true);

    try {
      await logout();
      navigate("/auth", { replace: true });
    } catch (error) {
      alert("Logout failed. Please try again.");
    } finally {
      setLoggingOut(false);
    }
  }

  return (
    <aside className="sticky top-0 hidden h-screen w-64 shrink-0 flex-col overflow-y-auto border-r border-white/10 bg-[#0c101c]/95 p-5 md:flex">

      {/* Brand logo */}
      <Link
        to="/"
        className="mb-10 flex items-center gap-3"
      >
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-600 to-cyan-500">
          <GitBranch size={23} />
        </div>

        <span className="text-xl font-bold">
          Code<span className="text-violet-400">Trace</span>
        </span>
      </Link>

      <p className="mb-4 px-3 text-[10px] font-semibold tracking-[0.2em] text-slate-500">
        WORKSPACE
      </p>

      {/* Navigation buttons */}
      <nav className="flex flex-col gap-2">

      {navigation
  .filter((item) => PUBLIC_MODE || item.id !== "history")
  .map((item) => {          const Icon = item.icon;

          const isActive = activeSection === item.id;

          // Show lock icon for restricted guest features
          const isLocked =
            isGuest &&
            !["overview", "graph"].includes(item.id);

          return (
            <button
              key={item.id}
              onClick={() => setActiveSection(item.id)}
              className={`flex items-center gap-3 rounded-xl px-4 py-3 text-left text-sm transition-all ${
                isActive
                  ? "border border-violet-500/20 bg-violet-500/15 text-violet-300"
                  : "border border-transparent text-slate-400 hover:bg-white/5 hover:text-white"
              }`}
            >
              <Icon size={19} />

              <span className="flex-1">
                {item.label}
              </span>

              {isLocked && (
                <Lock
                  size={13}
                  className="text-slate-500"
                />
              )}
            </button>
          );
        })}

      </nav>

      {/* Bottom navigation */}
      <div className="mt-auto pt-8">

        {/* User profile */}
        {(user || PUBLIC_MODE) && (
          <div className="mb-4 rounded-xl border border-white/10 bg-white/5 p-3">

            <div className="flex items-center gap-3">

              {/* Avatar */}
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-violet-500/20 text-sm font-semibold text-violet-300">

                {user ? initials : <User size={19} />}

              </div>

              <div className="min-w-0 flex-1">

                <p className="truncate text-sm font-semibold">
                  {displayName}
                </p>

                <p className="mt-1 truncate text-[11px] text-slate-400">
                  {user?.email || "Limited demo access"}
                </p>

              </div>

            </div>

            <div className="mt-3 flex items-center gap-2 text-[10px]">

              <span
                className={`h-2 w-2 rounded-full ${
                  user ? "bg-emerald-400" : "bg-amber-400"
                }`}
              />

              <span className="text-slate-400">
                {user ? "Authenticated" : "Guest Mode"}
              </span>

            </div>

          </div>
        )}

        <div className="border-t border-white/10 pt-3">

          {/* Login or logout */}
          {user ? (
            <button
              onClick={handleLogout}
              disabled={loggingOut}
              className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm text-red-400 transition hover:bg-red-500/10 disabled:opacity-50"
            >
              <LogOut size={18} />

              {loggingOut ? "Logging out..." : "Logout"}

            </button>
          ) : PUBLIC_MODE ? (
            <Link
              to="/auth"
              className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm text-violet-400 transition hover:bg-violet-500/10"
            >
              <LogIn size={18} />

              Sign In

            </Link>
          ) : null}

          <Link
            to="/"
            className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm text-slate-400 transition hover:bg-white/5 hover:text-white"
          >
            <ArrowLeft size={18} />

            Back to Home

          </Link>

        </div>

      </div>

    </aside>
  );
}