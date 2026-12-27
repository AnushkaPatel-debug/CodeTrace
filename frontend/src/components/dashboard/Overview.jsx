import AnalysisCoverage from "./AnalysisCoverage";
import {
  Code2,
  Network,
  ShieldAlert,
  FlaskConical,
  GitCompare,
  ArrowRight,
  GitBranch,
  GitPullRequest,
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

  if (!report) {
    return (
      <div className="glass-panel flex min-h-[350px] flex-col items-center justify-center p-8 text-center">
        <Code2 size={48} className="mb-5 text-violet-400" />

        <h2 className="text-xl font-semibold">
          No Analysis Available
        </h2>

        <p className="mt-3 text-sm text-slate-400">
          Analyze a GitHub repository to view your report.
        </p>
      </div>
    );
  }

  const summary = report.summary;

  const risk = report.risk_analysis;

  const testing = report.test_recommendations?.summary;

  const skipped = report.skipped_files ?? [];

  const unresolved =
    report.dependency_graph?.new?.summary?.unresolved_calls;

  const riskColors = {
    LOW: "#22c55e",
    MEDIUM: "#eab308",
    HIGH: "#f97316",
    CRITICAL: "#ef4444",
  };

  return (
    <div className="space-y-6">

      {/* Repository information */}
      <div className="glass-panel space-y-5 p-6">

        <div className="flex flex-wrap items-center justify-between gap-4">

          <div>

            <p className="text-xs text-slate-400">
              ANALYZED REPOSITORY
            </p>

            <h2 className="mt-2 break-all text-xl font-semibold">
              {report.file_path}
            </h2>

            {report.repository_url && (
              <a
                href={report.repository_url}
                target="_blank"
                rel="noopener noreferrer"
                className="mt-2 block break-all text-sm text-violet-400 hover:underline"
              >
                {report.repository_url}
              </a>
            )}

          </div>

          <span className="rounded-full bg-emerald-500/10 px-4 py-2 text-xs font-medium text-emerald-500">
            {skipped.length
              ? "Completed with exclusions"
              : "Analysis Complete"}
          </span>

        </div>

        {/* Git commit information */}
        {report.base_commit && report.target_commit && (
          <div className="grid gap-4 sm:grid-cols-2">

            <div className="rounded-xl border border-white/10 p-4">

              <p className="flex items-center gap-2 text-xs text-slate-400">
                <GitBranch size={15} />
                Base Commit
              </p>

              <code className="mt-2 block break-all text-sm text-violet-400">
                {report.base_commit}
              </code>

            </div>

            <div className="rounded-xl border border-white/10 p-4">

              <p className="flex items-center gap-2 text-xs text-slate-400">
                <GitCompare size={15} />
                Target Commit
              </p>

              <code className="mt-2 block break-all text-sm text-cyan-400">
                {report.target_commit}
              </code>

            </div>

          </div>
        )}

        <div className="flex flex-wrap gap-6 text-sm text-slate-400">

          <span>
            Changed files:{" "}
            <strong>{report.changed_file_count ?? "—"}</strong>
          </span>

          <span>
            Skipped files:{" "}
            <strong>{skipped.length}</strong>
          </span>

          <span>
            Unresolved production calls:{" "}
            <strong>{unresolved ?? "—"}</strong>
          </span>

        </div>

        <p className="text-xs leading-relaxed text-amber-400">
          Static analysis may not resolve every dependency.
          Module-level changes and dynamic runtime behavior
          may require manual review.
        </p>

      </div>

      <AnalysisCoverage report={report} />

      {/* Dashboard metrics */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

        <MetricCard
          title="Functions Analyzed"
          value={summary?.total_functions ?? "—"}
          icon={Code2}
          color="#a78bfa"
          description="Production functions"
        />

        <MetricCard
          title="Affected Functions"
          value={summary?.total_affected ?? "—"}
          icon={Network}
          color="#22d3ee"
          description="Potential impact"
        />

        <MetricCard
          title="Risk Score"
          value={risk?.risk_score ?? "—"}
          icon={ShieldAlert}
          color={riskColors[risk?.risk_level] ?? "#94a3b8"}
          description={risk ? `${risk.risk_level} RISK` : "Not analyzed"}
        />

        <MetricCard
          title="Prioritized Tests"
          value={
            testing
              ? `${testing.recommended_tests}/${testing.total_tests}`
              : "—"
          }
          icon={FlaskConical}
          color="#2dd4bf"
          description="Discovered regression tests"
        />

      </div>

      {/* Risk analysis */}
      <RiskCenter risk={risk} />

      {/* Git changes */}
      <div className="glass-panel p-6">

        <div className="flex flex-wrap items-center justify-between gap-4">

          <div>
            <h2 className="text-lg font-semibold">Git Changes</h2>

            <p className="text-sm text-slate-400">
              Function-level changes across the repository.
            </p>
          </div>

          <button
            onClick={onViewChanges}
            className="flex items-center gap-2 rounded-xl bg-violet-600 px-4 py-3 text-sm text-white"
          >
            View Git Changes
            <ArrowRight size={16} />
          </button>

        </div>

        <div className="mt-6 grid grid-cols-3 gap-3">

          <div className="rounded-xl bg-emerald-500/10 p-4">
            <p className="text-2xl font-bold text-emerald-500">
              {report.added?.length ?? 0}
            </p>
            <p className="text-xs text-slate-400">Added</p>
          </div>

          <div className="rounded-xl bg-yellow-500/10 p-4">
            <p className="text-2xl font-bold text-yellow-500">
              {report.modified?.length ?? 0}
            </p>
            <p className="text-xs text-slate-400">Modified</p>
          </div>

          <div className="rounded-xl bg-red-500/10 p-4">
            <p className="text-2xl font-bold text-red-500">
              {report.deleted?.length ?? 0}
            </p>
            <p className="text-xs text-slate-400">Deleted</p>
          </div>

        </div>

      </div>

      {/* Test recommendations */}
      {testing && (
        <div className="glass-panel space-y-4 p-6">

          <div className="flex flex-wrap items-center justify-between gap-4">

            <div>

              <h2 className="text-lg font-semibold">
                Regression Test Recommendations
              </h2>

              <p className="mt-2 text-sm text-slate-400">
                {testing.recommended_tests} of {testing.total_tests}
                {" "} tests prioritized.
              </p>

            </div>

            <button
              onClick={onViewTests}
              className="flex items-center gap-2 rounded-xl bg-violet-600 px-4 py-3 text-sm text-white"
            >
              View Recommended Tests
              <ArrowRight size={16} />
            </button>

          </div>

          <div className="rounded-xl bg-cyan-500/10 p-4">

            <p className="text-3xl font-bold text-cyan-400">
              {testing.other_tests}
            </p>

            <p className="text-sm text-slate-400">
              Unprioritized tests
            </p>

          </div>

          <p className="text-xs text-amber-400">
            Unprioritized tests are not guaranteed safe to skip.
          </p>

        </div>
      )}

      <AIInsights
        ai={report.ai_explanation}
        loading={aiLoading}
        error={aiError}
      />

      <DependencyGraph
        key={JSON.stringify(report.dependency_graph)}
        graph={report.dependency_graph}
      />

    </div>
  );
}