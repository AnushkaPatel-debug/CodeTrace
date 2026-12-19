import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import ThemeToggle from "../components/ui/ThemeToggle";
import GitChanges from "../components/dashboard/GitChanges";
import TestRecommendations from "../components/dashboard/TestRecommendations";
import AIInsights from "../components/dashboard/AIInsights";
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
} from "lucide-react";
import RiskCenter from "../components/dashboard/RiskCenter";
import Sidebar from "../components/layout/Sidebar";
import Overview from "../components/dashboard/Overview";
import AnalyzeCode from "../components/dashboard/AnalyzeCode";
import ImpactPreview from "../components/ui/ImpactPreview";
import AuroraBackground from "../components/ui/AuroraBackground";

// Workspace section information
const sections = {
  overview: {
    title: "Intelligence Overview",
    description: "Understand the impact of your code changes.",
    icon: LayoutDashboard,
  },
  analyze: {
    title: "Analyze Code",
    description: "Start a new code change analysis.",
    icon: Code2,
  },
  changes: {
    title: "Git Changes",
    description: "Explore added, modified and deleted functions.",
    icon: GitCompare,
  },
  graph: {
    title: "Impact Graph",
    description: "Visualize how changes propagate.",
    icon: Network,
  },
  risk: {
    title: "Risk Center",
    description: "Understand the risk associated with changes.",
    icon: ShieldAlert,
  },
  testing: {
    title: "Test Recommendations",
    description: "Identify and prioritize relevant tests.",
    icon: FlaskConical,
  },
  insights: {
    title: "AI Insights",
    description: "Understand your analysis with AI explanations.",
    icon: Sparkles,
  },
};

export default function Workspace() {
  const [searchParams] = useSearchParams();

  const isDemo = searchParams.get("demo") === "1";

  // Demo opens Overview; Launch opens Analyze Code
  const [activeSection, setActiveSection] = useState(
    isDemo ? "overview" : "analyze"
  );

  // Store the actual backend analysis report
const [report, setReport] = useState(null);

// Receive results from AnalyzeCode
function handleAnalysisComplete(result) {
  setReport(result);
  setActiveSection("overview");
}

const currentSection = sections[activeSection];
  const SectionIcon = currentSection.icon;

  // Render the selected section
  function renderSection() {
    switch (activeSection) {
        case "overview":
            return (
                <Overview
  isDemo={isDemo}
  report={isDemo ? null : report}
  onViewChanges={() => setActiveSection("changes")}
  onViewTests={() => setActiveSection("testing")}
/>
            );

      // Display the analysis form
      case "analyze":
  return (
    <AnalyzeCode
      onAnalysisComplete={handleAnalysisComplete}
    />
  );
  case "changes":
  return (
    <GitChanges
      report={isDemo ? null : report}
    />
  );
  case "risk":
  return (
    <RiskCenter
      risk={isDemo ? null : report?.risk_analysis}
    />
  );
  case "testing":
  return (
    <TestRecommendations
      testing={
        isDemo ? null : report?.test_recommendations
      }
    />
  );
  case "insights":
  return (
    <AIInsights
      ai={isDemo ? null : report?.ai_explanation}
    />
  );

      case "graph":
        return isDemo ? (
          <ImpactPreview />
        ) : (
          <EmptyState
            icon={Network}
            title="No dependency graph yet"
            description="Run an analysis to visualize your dependencies."
          />
        );

      default:
        return (
          <EmptyState
            icon={SectionIcon}
            title={currentSection.title}
            description="This section will be connected during backend integration."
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

        {/* Main dashboard */}
        <div className="min-w-0 flex-1">

          {/* Top navigation */}
          <header className="flex flex-wrap items-center justify-between gap-4 border-b border-white/10 bg-[#080b14]/60 px-6 py-5 backdrop-blur-xl">

            <div className="flex items-center gap-3">

              <Link
                to="/"
                className="text-violet-400 md:hidden"
              >
                <GitBranch size={25} />
              </Link>

              <span className="text-sm text-slate-400">
                Workspace /
              </span>

              <span className="text-sm font-medium">
                {currentSection.title}
              </span>

            </div>

            {/* Analysis mode switch */}
<div className="flex flex-wrap items-center gap-2">

<ThemeToggle />

              <Link
                to="/workspace"
                onClick={() => setActiveSection("analyze")}
                className={`rounded-lg border px-4 py-2 text-xs transition ${
                  !isDemo
                    ? "border-violet-500/30 bg-violet-500/15 text-violet-300"
                    : "border-white/10 text-slate-400"
                }`}
              >
                New Analysis
              </Link>

              <Link
                to="/workspace?demo=1"
                onClick={() => setActiveSection("overview")}
                className={`rounded-lg border px-4 py-2 text-xs transition ${
                  isDemo
                    ? "border-violet-500/30 bg-violet-500/15 text-violet-300"
                    : "border-white/10 text-slate-400"
                }`}
              >
                Demo Mode
              </Link>

            </div>

          </header>

          {/* Mobile navigation */}
          <nav className="flex gap-2 overflow-x-auto border-b border-white/10 p-3 md:hidden">

            {Object.entries(sections).map(([id, section]) => {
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

            {/* Section heading */}
            <div className="mb-8">

              <div className="mb-3 flex items-center gap-2 text-xs tracking-widest text-violet-400">

                <span className="h-2 w-2 rounded-full bg-violet-400" />

                {isDemo
                  ? "DEMO WORKSPACE"
                  : "ANALYSIS WORKSPACE"}

              </div>

              <h1 className="text-3xl font-bold tracking-tight md:text-4xl">
                {currentSection.title}
              </h1>

              <p className="mt-3 text-sm text-slate-400">
                {currentSection.description}
              </p>

            </div>

            {/* Active section */}
            {renderSection()}

            {/* Mobile back button */}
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

// Reusable empty-state component
function EmptyState({
  icon: Icon,
  title,
  description,
}) {
  return (
    <div className="glass-panel flex min-h-[350px] flex-col items-center justify-center p-10 text-center">

      <div className="mb-6 flex h-20 w-20 items-center justify-center rounded-2xl border border-violet-500/20 bg-violet-500/10">
        <Icon size={36} className="text-violet-400" />
      </div>

      <h2 className="text-2xl font-semibold">
        {title}
      </h2>

      <p className="mt-3 max-w-md text-sm leading-relaxed text-slate-400">
        {description}
      </p>

    </div>
  );
}