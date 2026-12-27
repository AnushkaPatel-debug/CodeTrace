import { useState, useRef, useEffect } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import { saveAnalysis } from "../services/history";

import {
  GitBranch,
  ArrowLeft,
  Code2,
  Network,
  ShieldAlert,
  FlaskConical,
  GitCompare,
  Sparkles,
  LayoutDashboard,
  History,
} from "lucide-react";

import Sidebar from "../components/layout/Sidebar";
import Overview from "../components/dashboard/Overview";
import AnalyzeCode from "../components/dashboard/AnalyzeCode";
import GitChanges from "../components/dashboard/GitChanges";
import RiskCenter from "../components/dashboard/RiskCenter";
import TestRecommendations from "../components/dashboard/TestRecommendations";
import AIInsights from "../components/dashboard/AIInsights";
import DependencyGraph from "../components/dashboard/DependencyGraph";
import AnalysisHistory from "../components/dashboard/AnalysisHistory";

import AuroraBackground from "../components/ui/AuroraBackground";
import ThemeToggle from "../components/ui/ThemeToggle";

import {
  generateAIExplanation,
  PUBLIC_MODE,
} from "../services/api";

// Workspace navigation configuration
const sections = {
  overview: {
    title: "Overview",
    description: "Your complete code intelligence dashboard.",
    icon: LayoutDashboard,
  },

  analyze: {
    title: "Analyze Code",
    description: "Analyze Git changes and discover their impact.",
    icon: Code2,
  },

  changes: {
    title: "Git Changes",
    description: "Explore added, modified and deleted functions.",
    icon: GitCompare,
  },

  graph: {
    title: "Dependency Graph",
    description: "Visualize dependencies and impact propagation.",
    icon: Network,
  },

  risk: {
    title: "Risk Analysis",
    description: "Understand the risk associated with code changes.",
    icon: ShieldAlert,
  },

  testing: {
    title: "Test Recommendations",
    description: "Identify regression tests that matter most.",
    icon: FlaskConical,
  },

  insights: {
    title: "AI Insights",
    description: "Understand code changes through AI explanations.",
    icon: Sparkles,
  },

  history: {
    title: "Analysis History",
    description: "Access your previously saved analyses.",
    icon: History,
  },
};

export default function Workspace() {
  const { user, loading, logout } = useAuth();
  const navigate = useNavigate();

  // Default workspace section
  const [report, setReport] = useState(() => {
    if (PUBLIC_MODE) return null;

    try {
      const saved = sessionStorage.getItem("codetrace_report");
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const [activeSection, setActiveSection] = useState(
    report ? "overview" : "analyze"
  );

  useEffect(() => {
    if (PUBLIC_MODE) return;

    try {
      if (report) {
        sessionStorage.setItem(
          "codetrace_report",
          JSON.stringify(report)
        );
      } else {
        sessionStorage.removeItem("codetrace_report");
      }
    } catch (error) {
      console.warn("Unable to save analysis:", error);
    }
  }, [report]);

  // AI generation status
  const [aiLoading, setAiLoading] = useState(false);
  const [aiError, setAiError] = useState("");

  // Track latest analysis request
  const analysisId = useRef(0);

  async function handleLogout() {
    try {
      await logout();
      navigate("/auth", { replace: true });
    } catch {
      alert("Logout failed. Please try again.");
    }
  }

  // Receive backend analysis results
  async function handleAnalysisComplete(result) {
    const currentId = ++analysisId.current;

    // Display analysis immediately
    setReport(result);
    setActiveSection("overview");

    // Save authenticated user's analysis history
    if (PUBLIC_MODE && user) {
      saveAnalysis(user.id, result).catch((error) => {
        console.error("History save failed:", error.message);
      });
    }

    // Public endpoint already includes AI insights
    if (PUBLIC_MODE) {
      setAiLoading(false);
      setAiError("");
      return;
    }

    // Generate AI insights independently in local mode
    setAiLoading(true);
    setAiError("");

    try {
      const explanation = await generateAIExplanation(result);

      // Ignore outdated AI requests
      if (currentId !== analysisId.current) return;

      setReport((previous) => ({
        ...previous,
        ai_explanation: explanation,
      }));
    } catch {
      if (currentId === analysisId.current) {
        setAiError("Unable to generate AI insights.");
      }
    } finally {
      if (currentId === analysisId.current) {
        setAiLoading(false);
      }
    }
  }

  // Wait for authentication initialization
  if (PUBLIC_MODE && loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        Loading workspace...
      </div>
    );
  }

  // Require authentication for public deployment
  if (PUBLIC_MODE && !user) {
    return <Navigate to="/auth" replace />;
  }

  const currentSection = sections[activeSection];
  const SectionIcon = currentSection.icon;

  // Render selected workspace section
  function renderSection() {
    switch (activeSection) {
      case "overview":
        return (
          <Overview
            report={report}
            aiLoading={aiLoading}
            aiError={aiError}
            onViewChanges={() => setActiveSection("changes")}
            onViewTests={() => setActiveSection("testing")}
          />
        );

      case "analyze":
        return (
          <AnalyzeCode
            onAnalysisComplete={handleAnalysisComplete}
          />
        );

      case "changes":
        return <GitChanges report={report} />;

      case "risk":
        return <RiskCenter risk={report?.risk_analysis} />;

      case "testing":
        return (
          <TestRecommendations
            testing={report?.test_recommendations}
          />
        );

      case "insights":
        return (
          <AIInsights
            ai={report?.ai_explanation}
            loading={aiLoading}
            error={aiError}
          />
        );

      case "history":
        return PUBLIC_MODE && user ? (
          <AnalysisHistory
            key={user.id}
            onOpen={(savedReport) => {
              // Invalidate old AI requests
              analysisId.current++;

              // Restore saved report
              setReport(savedReport);
              setAiLoading(false);
              setAiError("");
              setActiveSection("overview");
            }}
          />
        ) : null;

      case "graph":
        return (
          <DependencyGraph
            key={JSON.stringify(report?.dependency_graph)}
            graph={report?.dependency_graph}
          />
        );

      default:
        return (
          <EmptyState
            icon={SectionIcon}
            title={currentSection.title}
            description="This section is currently unavailable."
          />
        );
    }
  }

  return (
    <main className="relative min-h-screen">
      <AuroraBackground />

      <div className="relative z-10 flex min-h-screen">

        {/* Desktop sidebar */}
        <Sidebar
          activeSection={activeSection}
          setActiveSection={setActiveSection}
        />

        <div className="min-w-0 flex-1">

          {/* Top navigation */}
          <header className="flex flex-wrap items-center justify-between gap-4 border-b border-white/10 bg-[#080b14]/60 px-6 py-5 backdrop-blur-xl">

            <div className="flex items-center gap-3">
              <Link to="/" className="text-violet-400 md:hidden">
                <GitBranch size={25} />
              </Link>

              <span className="text-sm text-slate-400">
                Workspace /
              </span>

              <span className="text-sm font-medium">
                {currentSection.title}
              </span>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <ThemeToggle />

              {user && (
                <button
                  onClick={handleLogout}
                  className="md:hidden rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-2 text-xs text-red-400 transition hover:bg-red-500/20"
                >
                  Logout
                </button>
              )}

              <button
                type="button"
                onClick={() => setActiveSection("analyze")}
                className="rounded-lg border border-violet-500/30 bg-violet-500/15 px-4 py-2 text-xs text-violet-300 transition"
              >
                New Analysis
              </button>
            </div>
          </header>

          {/* Mobile navigation */}
          <nav className="flex gap-2 overflow-x-auto border-b border-white/10 p-3 md:hidden">
            {Object.entries(sections)
              .filter(([id]) => PUBLIC_MODE || id !== "history")
              .map(([id, section]) => {
                const Icon = section.icon;

                return (
                  <button
                    key={id}
                    onClick={() => setActiveSection(id)}
                    className={`flex shrink-0 items-center gap-2 rounded-lg px-3 py-2 text-xs ${
                      activeSection === id
                        ? "bg-violet-500/15 text-violet-300"
                        : "text-slate-400"
                    }`}
                  >
                    <Icon size={15} />

                    {section.title}
                  </button>
                );
              })}
          </nav>

          {/* Dashboard content */}
          <section className="mx-auto max-w-[1600px] p-5 md:p-8">

            <div className="mb-8">
              <div className="mb-3 flex items-center gap-2 text-xs tracking-widest text-violet-400">
                <span className="h-2 w-2 rounded-full bg-violet-400" />
                ANALYSIS WORKSPACE
              </div>

              <div className="flex items-center gap-3">
                <SectionIcon
                  size={30}
                  className="text-violet-400"
                />

                <h1 className="text-2xl font-bold md:text-3xl">
                  {currentSection.title}
                </h1>
              </div>

              <p className="mt-3 text-sm text-slate-400">
                {currentSection.description}
              </p>
            </div>

            {/* Active section */}
            {renderSection()}

            <Link
              to="/"
              className="mt-8 flex items-center gap-2 text-sm text-slate-400 md:hidden"
            >
              <ArrowLeft size={16} />
              Back to Home
            </Link>
          </section>
        </div>
      </div>
    </main>
  );
}

// Reusable empty state
function EmptyState({ icon: Icon, title, description }) {
  return (
    <div className="glass-panel flex min-h-[350px] flex-col items-center justify-center p-8 text-center">
      <Icon size={48} className="mb-5 text-violet-400" />

      <h2 className="text-xl font-semibold">{title}</h2>

      <p className="mt-3 text-sm text-slate-400">
        {description}
      </p>
    </div>
  );
}