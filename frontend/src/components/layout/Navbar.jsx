import {
    GitBranch,
    ArrowUpRight,
    LogIn,
    LogOut,
  } from "lucide-react";
  
  import { useState } from "react";
  import { Link, useNavigate } from "react-router-dom";
  import ThemeToggle from "../ui/ThemeToggle";
  import { useAuth } from "../../context/AuthContext";
  import { PUBLIC_MODE } from "../../services/api";
  
  export default function Navbar() {
    const { user, loading, logout } = useAuth();
    const navigate = useNavigate();
  
    const [loggingOut, setLoggingOut] = useState(false);
  
    const requiresLogin = PUBLIC_MODE && !user;
  
    // Handle logout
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
      <header className="relative z-50 border-b border-white/5">
  
        <nav className="mx-auto flex min-h-20 max-w-7xl flex-wrap items-center justify-between gap-3 px-6 py-3">
  
          {/* Brand logo */}
          <Link to="/" className="flex items-center gap-3">
  
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-600 to-cyan-500">
              <GitBranch size={23} color="white" />
            </div>
  
            <span className="text-xl font-bold tracking-tight">
              Code<span className="text-violet-400">Trace</span>
            </span>
  
          </Link>
  
          {/* Navigation links */}
          <div className="hidden items-center gap-8 text-sm text-slate-400 md:flex">
  
            <Link
              to={requiresLogin ? "/auth" : "/workspace"}
              className="transition hover:text-white"
            >
              Workspace
            </Link>
  
            <Link
              to="/workspace?demo=1"
              className="transition hover:text-white"
            >
              Interactive Demo
            </Link>
  
            <a
              href="https://github.com/AnushkaPatel-debug/CodeTrace"
              target="_blank"
              rel="noopener noreferrer"
              className="transition hover:text-white"
            >
              GitHub
            </a>
  
          </div>
  
          {/* Authentication controls */}
          <div className="flex flex-wrap items-center gap-3">
  
            <ThemeToggle />
  
            {PUBLIC_MODE && loading ? (
              <span className="text-xs text-slate-400">
                Loading...
              </span>
            ) : user ? (
  
              <button
                onClick={handleLogout}
                disabled={loggingOut}
                className="flex items-center gap-2 rounded-xl border border-red-500/20 px-4 py-3 text-sm text-red-400 transition hover:bg-red-500/10 disabled:opacity-50"
              >
                <LogOut size={16} />
                {loggingOut ? "Logging out..." : "Logout"}
              </button>
  
            ) : PUBLIC_MODE ? (
  
              <Link
                to="/auth"
                className="flex items-center gap-2 rounded-xl border border-white/10 px-4 py-3 text-sm font-semibold transition hover:bg-white/5"
              >
                <LogIn size={16} />
                Sign In
              </Link>
  
            ) : null}
  
            <Link
              to={requiresLogin ? "/auth" : "/workspace"}
              className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-4 py-3 text-sm font-semibold transition hover:brightness-125"
            >
              {requiresLogin ? "Get Started" : "Open Workspace"}
              <ArrowUpRight size={16} />
            </Link>
  
          </div>
  
        </nav>
  
      </header>
    );
  }