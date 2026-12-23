import {
  Code2,
  Network,
  ShieldAlert,
  FlaskConical,
  GitCompare,
  ArrowRight,
} from "lucide-react";

import MetricCard from "./MetricCard";
import RiskCenter from "./RiskCenter";
import AIInsights from "./AIInsights";
import DependencyGraph from "./DependencyGraph";

export default function Overview({
  report,
  aiLoading,
  aiError,
  onViewChanges,
  onViewTests,
}) {
  // Retrieve actual backend analysis results
  const summary = report?.summary;
  const risk = report?.risk_analysis;
  const testing = report?.test_recommendations?.summary;

  const riskColors = {
    LOW: "#22c55e",
    MEDIUM: "#eab308",
    HIGH: "#f97316",
    CRITICAL: "#ef4444",
  };

  // Display empty state before analysis
  if (!report) {
    return (
      <div className="glass-panel flex min-h-[350px] flex-col items-center justify-center p-8 text-center">
        <Code2 size={48} className="mb-5 text-violet-400" />

        <h2 className="text-xl font-semibold">
          No Analysis Available
        </h2>

        <p className="mt-3 text-sm text-slate-400">
          Run a code analysis to view dependencies, risk scores
          and regression test recommendations.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">

      {/* Report information */}
      <div className="glass-panel flex flex-wrap items-center justify-between gap-3 p-5">
        <div>
          <p className="text-xs text-slate-400">
            ANALYZED FILE
          </p>

          <h2 className="mt-1 font-semibold">
            {report.file_path}
          </h2>
        </div>

        <span className="rounded-full bg-emerald-500/10 px-4 py-2 text-xs font-medium text-emerald-500">
          Analysis Complete
        </span>
      </div>

      {/* Dashboard metrics */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

        <MetricCard
          title="Functions Analyzed"
          value={summary?.total_functions ?? "—"}
          icon={Code2}
          color="#a78bfa"
          description="Functions detected"
        />

        <MetricCard
          title="Affected Functions"
          value={summary?.total_affected ?? "—"}
          icon={Network}
          color="#22d3ee"
          description="Potential downstream impact"
        />

        <MetricCard
          title="Risk Score"
          value={risk?.risk_score ?? "—"}
          icon={ShieldAlert}
          color={riskColors[risk?.risk_level] ?? "#94a3b8"}
          description={
            risk ? `${risk.risk_level} RISK` : "Not analyzed"
          }
        />

        <MetricCard
          title="Potential Test Reduction"
          value={
            testing
              ? `${testing.potential_test_reduction}%`
              : "—"
          }
          icon={FlaskConical}
          color="#2dd4bf"
          description="Estimated by test count"
        />
      </div>

      {/* Risk analysis */}
      <RiskCenter risk={risk} />

      {/* Git changes summary */}
      <div className="glass-panel p-6">

        <div className="flex flex-wrap items-center justify-between gap-4">

          <div className="flex items-center gap-3">
            <GitCompare
              size={24}
              className="text-violet-400"
            />

            <div>
              <h2 className="text-lg font-semibold">
                Git Changes
              </h2>

              <p className="text-sm text-slate-400">
                Explore function-level modifications.
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onViewChanges}
            className="flex items-center gap-2 rounded-xl bg-violet-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-violet-500"
          >
            View Git Changes
            <ArrowRight size={16} />
          </button>
        </div>

        {/* Change counts */}
        <div className="mt-6 grid grid-cols-3 gap-3">

          <div className="rounded-xl bg-emerald-500/10 p-4">
            <p className="text-2xl font-bold text-emerald-500">
              {report.added?.length ?? "—"}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              Added
            </p>
          </div>

          <div className="rounded-xl bg-yellow-500/10 p-4">
            <p className="text-2xl font-bold text-yellow-500">
              {report.modified?.length ?? "—"}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              Modified
            </p>
          </div>

          <div className="rounded-xl bg-red-500/10 p-4">
            <p className="text-2xl font-bold text-red-500">
              {report.deleted?.length ?? "—"}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              Deleted
            </p>
          </div>
        </div>
      </div>

      {/* Test recommendations */}
      {testing && (
        <div className="glass-panel p-6">

          <div className="flex flex-wrap items-center justify-between gap-4">

            <div>
              <h2 className="text-lg font-semibold">
                Test Recommendations
              </h2>

              <p className="text-sm text-slate-400">
                {testing.recommended_tests} of{" "}
                {testing.total_tests} tests recommended.
              </p>
            </div>

            <button
              type="button"
              onClick={onViewTests}
              className="flex items-center gap-2 rounded-xl bg-violet-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-violet-500"
            >
              View Recommended Tests
              <ArrowRight size={16} />
            </button>
          </div>

          <div className="mt-5 rounded-xl bg-cyan-500/10 p-4">

            <p className="text-3xl font-bold text-cyan-400">
              {testing.potential_test_reduction}%
            </p>

            <p className="text-sm text-slate-400">
              Potential test count reduction
            </p>

            <p className="mt-2 text-xs text-slate-400">
              Static recommendations do not guarantee that
              remaining tests can safely be skipped.
            </p>
          </div>
        </div>
      )}

      {/* AI insights */}
      <AIInsights
        ai={report.ai_explanation}
        loading={aiLoading}
        error={aiError}
      />

      {/* Actual dependency graph */}
      <DependencyGraph
        key={JSON.stringify(report?.dependency_graph)}
        graph={report?.dependency_graph}
      />

    </div>
  );
}