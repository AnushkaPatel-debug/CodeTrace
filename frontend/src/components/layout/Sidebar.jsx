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
  } from "lucide-react";
  
  import { Link } from "react-router-dom";
  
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
  ];
  
  export default function Sidebar({
    activeSection,
    setActiveSection,
  }) {
    return (
      <aside className="sticky top-0 hidden h-screen w-64 shrink-0 flex-col border-r border-white/10 bg-[#0c101c]/95 p-5 md:flex">
  
        {/* Brand logo */}
        <Link
          to="/"
          className="mb-12 flex items-center gap-3"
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
  
          {navigation.map((item) => {
            const Icon = item.icon;
  
            const isActive = activeSection === item.id;
  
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
  
                {item.label}
              </button>
            );
          })}
  
        </nav>
  
        {/* Bottom navigation */}
        <div className="mt-auto border-t border-white/10 pt-5">
  
          <Link
            to="/"
            className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm text-slate-400 transition hover:bg-white/5 hover:text-white"
          >
            <ArrowLeft size={18} />
  
            Back to Home
          </Link>
  
        </div>
  
      </aside>
    );
  }