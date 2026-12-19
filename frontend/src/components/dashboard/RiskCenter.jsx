import { ShieldAlert, Info } from "lucide-react";
import { motion } from "motion/react";

// Risk level colors
const riskColors = {
  LOW: "#22c55e",
  MEDIUM: "#eab308",
  HIGH: "#f97316",
  CRITICAL: "#ef4444",
};

// Risk factor labels and maximum contributions
const factors = [
  { key: "affected_percentage", label: "Affected Percentage", weight: 35 },
  { key: "direct_impact", label: "Direct Impact", weight: 25 },
  { key: "change_severity", label: "Change Severity", weight: 20 },
  { key: "propagation_depth", label: "Propagation Depth", weight: 10 },
  { key: "changed_percentage", label: "Changed Percentage", weight: 10 },
];

export default function RiskCenter({ risk }) {

  if (!risk) {
    return (
      <div className="glass-panel p-8 text-center">
        <p className="text-slate-400">
          Run an analysis to view risk details.
        </p>
      </div>
    );
  }

  const score = risk.risk_score;
  const level = risk.risk_level;
  const color = riskColors[level] ?? "#94a3b8";

  return (
    <div className="glass-panel p-6">

      {/* Section heading */}
      <div className="mb-6 flex items-center gap-3">
        <ShieldAlert size={24} style={{ color }} />

        <div>
          <h2 className="text-xl font-semibold">
            Risk Analysis
          </h2>

          <p className="text-sm text-slate-400">
            Understand the risk of your code changes.
          </p>
        </div>
      </div>

      <div className="grid gap-8 lg:grid-cols-2">

        {/* Circular risk indicator */}
        <div className="flex flex-col items-center justify-center">

          <div className="relative h-48 w-48">

            <svg
              viewBox="0 0 160 160"
              className="h-full w-full -rotate-90"
            >
              <circle
                cx="80"
                cy="80"
                r="65"
                fill="none"
                stroke="currentColor"
                strokeOpacity="0.08"
                strokeWidth="12"
              />

              <motion.circle
                cx="80"
                cy="80"
                r="65"
                fill="none"
                stroke={color}
                strokeWidth="12"
                strokeLinecap="round"
                pathLength={1}
                initial={{ pathLength: 0 }}
                animate={{ pathLength: score / 100 }}
                transition={{ duration: 1 }}
              />
            </svg>

            <div className="absolute inset-0 flex flex-col items-center justify-center">

              <span
                className="text-4xl font-bold"
                style={{ color }}
              >
                {score}
              </span>

              <span className="text-sm text-slate-400">
                out of 100
              </span>

            </div>
          </div>

          <span
            className="mt-4 rounded-full px-5 py-2 text-sm font-semibold"
            style={{
              color,
              backgroundColor: `${color}18`,
            }}
          >
            {level} RISK
          </span>

        </div>

        {/* Risk factor breakdown */}
        <div className="space-y-5">

          <h3 className="font-semibold">
            Weighted Risk Contributions
          </h3>

          {factors.map((factor) => {

            const contribution =
              risk.weighted_contributions?.[factor.key] ?? 0;

            const percentage =
              (contribution / factor.weight) * 100;

            return (
              <div key={factor.key}>

                <div className="mb-2 flex justify-between text-sm">

                  <span className="text-slate-400">
                    {factor.label}
                  </span>

                  <span className="font-medium">
                    {contribution} / {factor.weight}
                  </span>

                </div>

                <div className="h-2 overflow-hidden rounded-full bg-slate-500/15">

                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${percentage}%` }}
                    transition={{ duration: 0.8 }}
                    className="h-full rounded-full bg-gradient-to-r from-violet-600 to-cyan-400"
                  />

                </div>

              </div>
            );
          })}

        </div>
      </div>

      {/* Risk explanations */}
      <div className="mt-8 border-t border-white/10 pt-6">

        <h3 className="mb-4 font-semibold">
          Risk Factors Explained
        </h3>

        <div className="space-y-3">

          {risk.explanations?.map((explanation, index) => (
            <div
              key={index}
              className="flex items-start gap-3 text-sm text-slate-400"
            >
              <Info
                size={16}
                className="mt-0.5 shrink-0 text-violet-400"
              />

              {explanation}
            </div>
          ))}

        </div>

        <p className="mt-5 text-xs text-slate-400">
          This score is a heuristic assessment of code change
          risk, not a probability of software failure.
        </p>

      </div>

    </div>
  );
}