import {
    Code2,
    Network,
    ShieldAlert,
    FlaskConical,
  } from "lucide-react";
  
  import MetricCard from "./MetricCard";
  import ImpactPreview from "../ui/ImpactPreview";
  
  export default function Overview({ isDemo }) {
  
    // Display sample values only in demo mode
    const metrics = [
      {
        title: "Functions Analyzed",
        value: isDemo ? "04" : "—",
        icon: Code2,
        color: "#a78bfa",
        description: "Total discovered functions",
      },
      {
        title: "Affected Functions",
        value: isDemo ? "02" : "—",
        icon: Network,
        color: "#22d3ee",
        description: "Direct and indirect impact",
      },
      {
        title: "Risk Score",
        value: isDemo ? "50.5" : "—",
        icon: ShieldAlert,
        color: "#fb923c",
        description: isDemo
          ? "Medium risk"
          : "Awaiting analysis",
      },
      {
        title: "Potential Test Reduction",
        value: isDemo ? "25%" : "—",
        icon: FlaskConical,
        color: "#2dd4bf",
        description: "Estimated test selection reduction",
      },
    ];
  
    return (
      <div>
  
        {/* Overview metric cards */}
        <div className="mb-8 grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
  
          {metrics.map((metric) => (
            <MetricCard
              key={metric.title}
              {...metric}
            />
          ))}
  
        </div>
  
        {/* Dependency graph */}
        {isDemo ? (
          <ImpactPreview />
        ) : (
          <div className="glass-panel p-12 text-center">
  
            <Network
              size={48}
              className="mx-auto mb-5 text-violet-400"
            />
  
            <h2 className="text-xl font-semibold">
              No analysis yet
            </h2>
  
            <p className="mt-3 text-sm text-slate-400">
              Start a new analysis to visualize your
              code dependencies and impact.
            </p>
  
          </div>
        )}
  
      </div>
    );
  }