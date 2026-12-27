import { useState } from "react";
import {
  FlaskConical,
  AlertTriangle,
  Search,
  Copy,
} from "lucide-react";

const priorityColors = {
  CRITICAL: "#ef4444",
  HIGH: "#f97316",
  MEDIUM: "#eab308",
  LOW: "#22c55e",
};

const priorityOrder = {
  CRITICAL: 0,
  HIGH: 1,
  MEDIUM: 2,
  LOW: 3,
};

export default function TestRecommendations({ testing }) {
  const [priority, setPriority] = useState("ALL");
  const [search, setSearch] = useState("");
  const [copyStatus, setCopyStatus] = useState("");

  if (!testing) {
    return (
      <div className="glass-panel p-8 text-center">
        <p className="text-slate-400">
          Run a repository analysis to view recommended tests.
        </p>
      </div>
    );
  }

  const summary = testing.summary ?? {};
  const tests = testing.recommended_tests ?? [];

  const total = summary.total_tests ?? 0;
  const recommended = summary.recommended_tests ?? tests.length;
  const remaining = summary.other_tests ?? Math.max(0, total - recommended);

  const percentage = total > 0
    ? (recommended / total) * 100
    : 0;

  const unprioritizedPercentage = total > 0
    ? (remaining / total) * 100
    : 0;

  const filteredTests = tests
    .filter((test) => {
      const matchesPriority =
        priority === "ALL" || test.priority === priority;

      const query = search.toLowerCase();

      const matchesSearch = [
        test.test_name,
        test.reason,
        ...(test.matched_functions ?? []),
      ]
        .join(" ")
        .toLowerCase()
        .includes(query);

      return matchesPriority && matchesSearch;
    })
    .sort(
      (a, b) =>
        (priorityOrder[a.priority] ?? 4) -
        (priorityOrder[b.priority] ?? 4)
    );

  const metrics = [
    {
      label: "Discovered Tests",
      value: total,
      color: "#a78bfa",
    },
    {
      label: "Prioritized Tests",
      value: recommended,
      color: "#22d3ee",
    },
    {
      label: "Unprioritized Tests",
      value: remaining,
      color: "#94a3b8",
    },
    {
      label: "Unprioritized Percentage",
      value: total > 0
        ? `${unprioritizedPercentage.toFixed(2)}%`
        : "—",
      color: "#eab308",
    },
  ];

  async function copyTests() {
    try {
      await navigator.clipboard.writeText(
        filteredTests
          .map((test) => test.test_name)
          .join("\n")
      );

      setCopyStatus("Test identifiers copied.");
    } catch {
      setCopyStatus("Unable to access clipboard.");
    }
  }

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
            Regression Test Intelligence
          </h2>

          <p className="text-sm text-slate-400">
            Prioritize tests using repository dependency analysis.
          </p>
        </div>
      </div>

      {/* Summary metrics */}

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

      {/* Prioritization progress */}

      <div className="rounded-xl border border-white/10 p-5">
        <div className="mb-3 flex justify-between text-sm">
          <span>Prioritized Test Percentage</span>

          <span className="text-cyan-400">
            {total > 0 ? `${percentage.toFixed(2)}%` : "—"}
          </span>
        </div>

        <div className="h-3 overflow-hidden rounded-full bg-slate-500/15">
          <div
            className="h-full rounded-full bg-gradient-to-r from-violet-600 to-cyan-400"
            style={{
              width: `${Math.min(100, percentage)}%`,
            }}
          />
        </div>
      </div>

      {/* Priority filters */}

      <div className="flex flex-wrap gap-2">
        {["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"].map(
          (level) => (
            <button
              key={level}
              onClick={() => {
                setPriority(level);
                setCopyStatus("");
              }}
              className={`rounded-lg border px-4 py-2 text-xs font-semibold ${
                priority === level
                  ? "border-violet-500/40 bg-violet-500/20 text-violet-400"
                  : "border-white/10 text-slate-400"
              }`}
            >
              {level}{" "}
              ({
                level === "ALL"
                  ? tests.length
                  : tests.filter(
                      (test) => test.priority === level
                    ).length
              })
            </button>
          )
        )}
      </div>

      {/* Search and copy */}

      <div className="flex flex-wrap items-center gap-3">
        <div className="flex min-w-0 flex-1 items-center gap-2 rounded-xl border border-white/10 p-3">
          <Search
            size={18}
            className="shrink-0 text-slate-400"
          />

          <input
            aria-label="Search tests"
            value={search}
            onChange={(event) => {
              setSearch(event.target.value);
              setCopyStatus("");
            }}
            placeholder="Search tests or matched functions..."
            className="w-full bg-transparent text-sm outline-none"
          />
        </div>

        <button
          onClick={copyTests}
          disabled={filteredTests.length === 0}
          className="flex items-center gap-2 rounded-xl bg-violet-500/15 px-4 py-3 text-sm text-violet-400 disabled:opacity-40"
        >
          <Copy size={16} />
          Copy Test IDs
        </button>
      </div>

      {copyStatus && (
        <p role="status" className="text-xs text-slate-400">
          {copyStatus}
        </p>
      )}

      {/* Test recommendations */}

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="font-semibold">
            Prioritized Test Cases
          </h3>

          <span className="text-xs text-slate-400">
            Showing {filteredTests.length} of {tests.length}
          </span>
        </div>

        {filteredTests.length === 0 && (
          <div className="rounded-xl border border-white/10 p-6 text-center text-sm text-slate-400">
            {total === 0
              ? "No tests were discovered by static analysis."
              : "No matching test recommendations."}
          </div>
        )}

        {filteredTests.map((test, index) => {
          const color =
            priorityColors[test.priority] ?? "#94a3b8";

          const [filePath, ...nameParts] =
            test.test_name.split("::");

          const testName =
            nameParts.join("::") || test.test_name;

          return (
            <div
              key={`${test.test_name}-${index}`}
              className="space-y-3 rounded-xl border border-white/10 p-4"
            >
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="min-w-0">
                  <code className="break-all text-sm font-medium">
                    {testName}
                  </code>

                  <p className="mt-1 break-all text-xs text-slate-400">
                    {filePath}
                  </p>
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

              <div className="rounded-lg bg-white/5 p-3">
                <p className="mb-1 text-xs font-semibold text-slate-400">
                  Recommendation Reason
                </p>

                <p className="text-sm">
                  {test.reason ?? "Static impact analysis"}
                </p>
              </div>

              <div>
                <p className="mb-2 text-xs text-slate-400">
                  Matched Source Functions
                </p>

                {(test.matched_functions ?? []).length > 0 ? (
                  test.matched_functions.map((name) => (
                    <code
                      key={name}
                      className="mb-2 block break-all rounded-lg bg-violet-500/10 p-2 text-xs text-violet-400"
                    >
                      {name}
                    </code>
                  ))
                ) : (
                  <p className="text-xs text-slate-400">
                    No explicit function match reported.
                  </p>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Analysis limitation */}

      <div className="flex items-start gap-3 rounded-xl bg-amber-500/5 p-4">
        <AlertTriangle
          size={20}
          className="shrink-0 text-amber-400"
        />

        <p className="text-xs leading-relaxed text-slate-400">
          Recommendations are based on static dependency
          analysis. Unprioritized tests are not guaranteed
          safe to skip. CodeTrace does not execute repository
          tests or measure runtime test coverage.
        </p>
      </div>
    </div>
  );
}