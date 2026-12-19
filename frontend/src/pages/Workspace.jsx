import { useState, useRef } from "react";
import { Link, useSearchParams } from "react-router-dom";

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

import Sidebar from "../components/layout/Sidebar";
import Overview from "../components/dashboard/Overview";
import AnalyzeCode from "../components/dashboard/AnalyzeCode";
import GitChanges from "../components/dashboard/GitChanges";
import RiskCenter from "../components/dashboard/RiskCenter";
import TestRecommendations from "../components/dashboard/TestRecommendations";
import AIInsights from "../components/dashboard/AIInsights";
import DependencyGraph from "../components/dashboard/DependencyGraph";

import ImpactPreview from "../components/ui/ImpactPreview";
import AuroraBackground from "../components/ui/AuroraBackground";
import ThemeToggle from "../components/ui/ThemeToggle";

import { generateAIExplanation } from "../services/api";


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
};


export default function Workspace() {

  // Detect demo mode from URL
  const [searchParams, setSearchParams] = useSearchParams();

  const isDemo = searchParams.get("demo") === "1";

  // Track active dashboard section
  const [activeSection, setActiveSection] = useState(
    isDemo ? "overview" : "analyze"
  );

  // Store actual backend analysis report
  const [report, setReport] = useState(null);

  // Independent AI generation status
  const [aiLoading, setAiLoading] = useState(false);

  // Store AI generation errors
  const [aiError, setAiError] = useState("");

  // Track latest analysis request
  const analysisId = useRef(0);


  // Receive static analysis results
  async function handleAnalysisComplete(result) {

    // Assign unique analysis ID
    const currentId = ++analysisId.current;

    // Exit demo mode when actual analysis completes
    if (isDemo) {
      setSearchParams(
        (previous) => {
          const next = new URLSearchParams(previous);
          next.delete("demo");
          return next;
        },
        { replace: true }
      );
    }

    // Display static results immediately
    setReport(result);
    setActiveSection("overview");

    // Public mode already includes AI insights
    if (PUBLIC_MODE) {
      setAiLoading(false);
      setAiError("");
      return;
    }

    // Start independent AI generation
    setAiLoading(true);
    setAiError("");

    try {

      const explanation = await generateAIExplanation(result);

      // Ignore outdated AI responses
      if (currentId !== analysisId.current) return;

      // Attach AI explanation to existing report
      setReport((previous) => ({
        ...previous,
        ai_explanation: explanation,
      }));

    } catch (error) {

      // Only update the latest analysis
      if (currentId === analysisId.current) {
        setAiError("Unable to generate AI insights.");
      }

    } finally {

      if (currentId === analysisId.current) {
        setAiLoading(false);
      }

    }
  }


  const currentSection = sections[activeSection];
  const SectionIcon = currentSection.icon;


  // Render the selected dashboard section
  function renderSection() {

    switch (activeSection) {

      case "overview":
        return (
          <Overview
            isDemo={isDemo}
            report={isDemo ? null : report}
            aiLoading={!isDemo && aiLoading}
            aiError={isDemo ? "" : aiError}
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
            loading={!isDemo && aiLoading}
            error={isDemo ? "" : aiError}
          />
        );


      case "graph":
        return isDemo ? (
          <ImpactPreview />
        ) : (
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


            {/* Render active section */}
            {renderSection()}


            {/* Mobile back to home */}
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


// Reusable empty state component
function EmptyState({
  icon: Icon,
  title,
  description,
}) {

  return (
    <div className="glass-panel flex min-h-[350px] flex-col items-center justify-center p-8 text-center">

      <Icon
        size={48}
        className="mb-5 text-violet-400"
      />

      <h2 className="text-xl font-semibold">
        {title}
      </h2>

      <p className="mt-3 text-sm text-slate-400">
        {description}
      </p>

    </div>
  );
}