import { FlaskConical, CheckCircle2, Info } from "lucide-react";

// Priority colors
const priorityColors = {
  CRITICAL: "#ef4444",
  HIGH: "#f97316",
  MEDIUM: "#eab308",
  LOW: "#22c55e",
};

export default function TestRecommendations({ testing }) {

  // Empty state
  if (!testing) {
    return (
      <div className="glass-panel p-8 text-center">
        <p className="text-slate-400">
          Run an analysis to view recommended tests.
        </p>
      </div>
    );
  }

  const summary = testing.summary;
  const tests = testing.recommended_tests ?? [];

  // Percentage of tests recommended
  const percentage = summary.total_tests > 0
    ? (summary.recommended_tests / summary.total_tests) * 100
    : 0;

  const metrics = [
    {
      label: "Total Tests",
      value: summary.total_tests,
      color: "#a78bfa",
    },
    {
      label: "Recommended",
      value: summary.recommended_tests,
      color: "#22d3ee",
    },
    {
      label: "Other Tests",
      value: summary.other_tests,
      color: "#94a3b8",
    },
    {
      label: "Potential Reduction",
      value: `${summary.potential_test_reduction}%`,
      color: "#2dd4bf",
    },
  ];

  return (
    <div className="glass-panel space-y-6 p-6">

      {/* Heading */}
      <div className="flex items-center gap-3">

        <FlaskConical
          size={26}
          className="text-violet-400"
        />

        <div>
          <h2 className="text-xl font-semibold">
            Regression Test Recommendations
          </h2>

          <p className="text-sm text-slate-400">
            Prioritize tests based on code impact.
          </p>
        </div>

      </div>

      {/* Testing metrics */}
      <div className="grid grid-cols-2 gap-4 xl:grid-cols-4">

        {metrics.map((metric) => (
          <div
            key={metric.label}
            className="rounded-xl border border-white/10 p-4"
          >
            <p className="text-xs text-slate-400">
              {metric.label}
            </p>

            <p
              className="mt-2 text-3xl font-bold"
              style={{ color: metric.color }}
            >
              {metric.value}
            </p>
          </div>
        ))}

      </div>

      {/* Recommended test percentage */}
      <div className="rounded-xl border border-white/10 p-5">

        <div className="mb-3 flex justify-between text-sm">
          <span>Recommended Test Selection</span>

          <span className="text-cyan-400">
            {percentage.toFixed(1)}%
          </span>
        </div>

        <div className="h-3 overflow-hidden rounded-full bg-slate-500/15">

          <div
            className="h-full rounded-full bg-gradient-to-r from-violet-600 to-cyan-400 transition-all duration-700"
            style={{ width: `${percentage}%` }}
          />

        </div>

      </div>

      {/* Recommended test list */}
      <div className="space-y-3">

        <h3 className="font-semibold">
          Prioritized Test Cases
        </h3>

        {tests.length === 0 && (
          <p className="text-sm text-slate-400">
            No matching regression tests detected.
          </p>
        )}

        {tests.map((test, index) => {

          const color =
            priorityColors[test.priority] ?? "#94a3b8";

          return (
            <div
              key={`${test.test_name}-${index}`}
              className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-white/10 p-4"
            >

              <div className="flex items-start gap-3">

                <CheckCircle2
                  size={20}
                  style={{ color }}
                />

                <div>
                  <code className="break-all text-sm font-medium">
                    {test.test_name}
                  </code>

                  <p className="mt-2 text-xs text-slate-400">
                    Matched functions:{" "}
                    {test.matched_functions.join(", ")}
                  </p>
                </div>

              </div>

              <span
                className="rounded-full px-3 py-1 text-xs font-semibold"
                style={{
                  color,
                  backgroundColor: `${color}15`,
                }}
              >
                {test.priority}
              </span>

            </div>
          );
        })}

      </div>

      {/* Important limitation */}
      <div className="flex items-start gap-3 rounded-xl bg-violet-500/5 p-4">

        <Info
          size={18}
          className="shrink-0 text-violet-400"
        />

        <p className="text-xs leading-relaxed text-slate-400">
          Recommendations are based on static dependency
          analysis. Potential test reduction is an estimate
          based on test count, not execution time or
          guaranteed test coverage.
        </p>

      </div>

    </div>
  );
}