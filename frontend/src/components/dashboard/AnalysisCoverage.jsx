import { Layers3, Info } from "lucide-react";

const languages = {
  python: {
    name: "Python",
    color: "#60a5fa",
  },
  javascript: {
    name: "JavaScript",
    color: "#facc15",
  },
  typescript: {
    name: "TypeScript",
    color: "#38bdf8",
  },
};

export default function AnalysisCoverage({ report }) {
  const coverage = report?.analysis_coverage;

  if (!coverage) return null;

  const nodes = report.dependency_graph?.new?.nodes ?? [];

  const counts = {};

  for (const node of nodes) {
    const language = node.language;

    counts[language] = (counts[language] ?? 0) + 1;
  }

  return (
    <div className="glass-panel space-y-5 p-6">
      <div className="flex items-center gap-3">
        <Layers3 size={24} className="text-violet-400" />

        <div>
          <h2 className="text-xl font-semibold">
            Analysis Coverage
          </h2>

          <p className="text-sm text-slate-400">
            Detected functions in the target revision.
          </p>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        {coverage.analyzed_languages.map((language) => {
          const details = languages[language] ?? {
            name: language,
            color: "#94a3b8",
          };

          return (
            <div
              key={language}
              className="rounded-xl border border-white/10 p-4"
            >
              <p style={{ color: details.color }}>
                {details.name}
              </p>

              <p className="mt-3 text-3xl font-bold">
                {counts[language] ?? 0}
              </p>

              <p className="text-xs text-slate-400">
                Functions
              </p>
            </div>
          );
        })}
      </div>

      {coverage.analyzed_languages.length === 0 && (
        <p className="text-sm text-slate-400">
          No supported functions were detected.
        </p>
      )}

      <div className="rounded-xl border border-white/10 p-4">
        <p className="text-sm font-medium">
          Test recommendation coverage
        </p>

        <p className="mt-2 text-sm text-slate-400">
          {coverage.test_recommendation_languages
            .map((language) => languages[language]?.name ?? language)
            .join(", ")}
        </p>
      </div>

      <div className="rounded-xl bg-amber-500/5 p-4">
        <div className="mb-3 flex items-center gap-2 text-amber-400">
          <Info size={16} />
          <p className="text-sm font-medium">
            Analysis limitations
          </p>
        </div>

        <ul className="space-y-2 pl-5 text-xs text-slate-400 list-disc">
          {(coverage.limitations ?? []).map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}