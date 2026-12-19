import {
  Code2,
  Network,
  ShieldAlert,
  FlaskConical,
} from "lucide-react";

import MetricCard from "./MetricCard";
import ImpactPreview from "../ui/ImpactPreview";
import RiskCenter from "./RiskCenter";
import { GitCompare, ArrowRight } from "lucide-react";
import AIInsights from "./AIInsights";

export default function Overview({
  isDemo,
  report,
  onViewChanges,
  onViewTests,
}) {

  // Use sample values only in demo mode
  const summary = isDemo
    ? {
        total_functions: 4,
        total_affected: 2,
      }
    : report?.summary;

  const risk = isDemo
    ? {
        risk_score: 50.5,
        risk_level: "MEDIUM",
      }
    : report?.risk_analysis;

  const testing = isDemo
    ? {
        potential_test_reduction: 25,
      }
    : report?.test_recommendations?.summary;

  // Choose color based on risk level
  const riskColors = {
    LOW: "#22c55e",
    MEDIUM: "#eab308",
    HIGH: "#f97316",
    CRITICAL: "#ef4444",
  };

  return (
    <div className="space-y-6">

      {/* Report information */}
      {report && !isDemo && (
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
      )}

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
          color={
            riskColors[risk?.risk_level] ?? "#94a3b8"
          }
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

      {/* Live risk analysis */}
{report && !isDemo && (
  <RiskCenter risk={report.risk_analysis} />
)}
{/* Compact Git changes summary */}
{report && !isDemo && (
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
          {report.added.length}
        </p>
        <p className="mt-1 text-xs text-slate-400">
          Added
        </p>
      </div>

      <div className="rounded-xl bg-yellow-500/10 p-4">
        <p className="text-2xl font-bold text-yellow-500">
          {report.modified.length}
        </p>
        <p className="mt-1 text-xs text-slate-400">
          Modified
        </p>
      </div>

      <div className="rounded-xl bg-red-500/10 p-4">
        <p className="text-2xl font-bold text-red-500">
          {report.deleted.length}
        </p>
        <p className="mt-1 text-xs text-slate-400">
          Deleted
        </p>
      </div>

    </div>

  </div>
)}
{/* Test recommendations summary */}
{report && !isDemo && testing && (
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

    </div>

  </div>
)}
{/* Live AI insights */}
{report && !isDemo && (
  <AIInsights ai={report.ai_explanation} />
)}

{/* Demo graph */}
      {isDemo ? (
        <ImpactPreview />
      ) : report ? (

        /* Actual affected functions */
        <div className="glass-panel p-6">

          <h2 className="text-xl font-semibold">
            Impact Summary
          </h2>

          <p className="mt-2 text-sm text-slate-400">
            Functions potentially affected by your code changes.
          </p>

          <div className="mt-6 space-y-3">

            {report.affected_functions.length === 0 && (
              <p className="text-sm text-slate-400">
                No downstream impact detected.
              </p>
            )}

            {report.affected_functions.map((item) => (
              <div
                key={item.function}
                className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-white/10 p-4"
              >

                <code className="text-sm font-medium">
                  {item.function}()
                </code>

                <div className="flex items-center gap-4">

                  <span className="text-xs text-slate-400">
                    Depth {item.distance}
                  </span>

                  <span
                    className={`rounded-full px-3 py-1 text-xs ${
                      item.distance === 1
                        ? "bg-orange-500/10 text-orange-500"
                        : "bg-cyan-500/10 text-cyan-500"
                    }`}
                  >
                    {item.distance === 1
                      ? "Direct Impact"
                      : "Indirect Impact"}
                  </span>

                </div>

              </div>
            ))}

          </div>

        </div>

      ) : (

        /* Before analysis */
        <div className="glass-panel flex min-h-[350px] flex-col items-center justify-center p-8 text-center">

          <Network
            size={48}
            className="mb-5 text-violet-400"
          />

          <h2 className="text-xl font-semibold">
            No analysis yet
          </h2>

          <p className="mt-3 text-sm text-slate-400">
            Run an analysis to view your code intelligence report.
          </p>

        </div>

      )}

    </div>
  );
}