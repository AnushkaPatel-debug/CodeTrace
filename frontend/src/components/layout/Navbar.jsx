import { GitBranch, ArrowUpRight } from "lucide-react";
import { Link } from "react-router-dom";
import ThemeToggle from "../ui/ThemeToggle";

export default function Navbar() {
  return (
    <header className="relative z-50 border-b border-white/5">

      <nav className="mx-auto flex h-20 max-w-7xl items-center justify-between px-6">

        <Link to="/" className="flex items-center gap-3">

          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-600 to-cyan-500">
            <GitBranch size={23} color="white" />
          </div>

          <span className="text-xl font-bold tracking-tight">
            Code<span className="text-violet-400">Trace</span>
          </span>

        </Link>
        <ThemeToggle />

        <div className="hidden items-center gap-8 text-sm text-slate-400 md:flex">

          <Link
            to="/workspace"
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

        <Link
          to="/workspace"
          className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-4 py-3 text-sm font-semibold transition hover:brightness-125"
        >
          Launch Workspace
          <ArrowUpRight size={16} />
        </Link>

      </nav>

    </header>
  );
}