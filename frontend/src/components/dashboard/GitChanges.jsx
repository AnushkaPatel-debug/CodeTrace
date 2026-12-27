import {
  GitCompare,
  Plus,
  Pencil,
  Trash2,
  Code2,
  FileCode,
  AlertTriangle,
  GitBranch,
} from "lucide-react";

export default function GitChanges({ report }) {
  if (!report) {
    return (
      <div className="glass-panel p-8 text-center">
        <p className="text-slate-400">
          Run a repository analysis to view Git changes.
        </p>
      </div>
    );
  }

  const changedFiles = report.changed_files ?? [];
  const affectedFunctions = report.affected_functions ?? [];
  const skippedFiles = report.skipped_files ?? [];

  const statusColors = {
    added: "#22c55e",
    modified: "#eab308",
    deleted: "#ef4444",
    type_changed: "#a78bfa",
    other: "#94a3b8",
  };

  const groups = [
    {
      title: "Added Functions",
      functions: report.added ?? [],
      icon: Plus,
      color: "#22c55e",
    },
    {
      title: "Modified Functions",
      functions: report.modified ?? [],
      icon: Pencil,
      color: "#eab308",
    },
    {
      title: "Deleted Functions",
      functions: report.deleted ?? [],
      icon: Trash2,
      color: "#ef4444",
    },
  ];

  return (
    <div className="glass-panel space-y-6 p-6">
      {/* Heading */}

      <div className="flex items-center gap-3">
        <GitCompare size={24} className="text-violet-400" />

        <div>
          <h2 className="text-xl font-semibold">
            Git Changes
          </h2>

          <p className="text-sm text-slate-400">
            Repository-wide changes between Git revisions.
          </p>
        </div>
      </div>

      {/* Repository information */}

      <div className="rounded-xl border border-white/10 p-4">
        <div className="mb-4 flex items-center gap-2">
          <GitBranch size={18} className="text-violet-400" />

          <span className="break-all font-medium">
            {report.repository_url ?? report.file_path}
          </span>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <p className="mb-1 text-xs text-slate-400">
              Base Commit
            </p>

            <code className="break-all text-xs">
              {report.base_commit ?? "Unavailable"}
            </code>
          </div>

          <div>
            <p className="mb-1 text-xs text-slate-400">
              Target Commit
            </p>

            <code className="break-all text-xs">
              {report.target_commit ?? "Unavailable"}
            </code>
          </div>
        </div>
      </div>

      {/* Changed files */}

      <div className="rounded-xl border border-white/10 p-5">
        <div className="mb-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <FileCode size={20} className="text-violet-400" />

            <h3 className="font-semibold">
              Changed Files
            </h3>
          </div>

          <span className="rounded-full bg-violet-500/10 px-3 py-1 text-sm text-violet-400">
            {report.changed_file_count ?? changedFiles.length}
          </span>
        </div>

        {changedFiles.length === 0 ? (
          <p className="text-sm text-slate-400">
            No changed files reported.
          </p>
        ) : (
          <div className="max-h-96 space-y-2 overflow-y-auto">
            {changedFiles.map((file) => (
              <div
                key={file.file_path}
                className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-white/5 p-3"
              >
                <code className="min-w-0 break-all text-xs">
                  {file.file_path}
                </code>

                <span
                  className="rounded-full px-3 py-1 text-xs uppercase"
                  style={{
                    color:
                      statusColors[file.status] ??
                      statusColors.other,
                    backgroundColor: `${
                      statusColors[file.status] ??
                      statusColors.other
                    }15`,
                  }}
                >
                  {file.status}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Function-level changes */}

      <div>
        <h3 className="mb-4 font-semibold">
          Function-Level Changes
        </h3>

        <div className="grid gap-4 lg:grid-cols-3">
          {groups.map((group) => {
            const Icon = group.icon;

            return (
              <div
                key={group.title}
                className="min-w-0 rounded-xl border border-white/10 p-5"
              >
                <div className="flex items-center gap-3">
                  <Icon
                    size={20}
                    style={{ color: group.color }}
                  />

                  <h3 className="text-sm font-medium">
                    {group.title}
                  </h3>
                </div>

                <p
                  className="my-4 text-3xl font-bold"
                  style={{ color: group.color }}
                >
                  {group.functions.length}
                </p>

                <div className="max-h-80 space-y-2 overflow-y-auto">
                  {group.functions.length === 0 ? (
                    <p className="text-xs text-slate-400">
                      No functions in this category.
                    </p>
                  ) : (
                    group.functions.map((name) => {
                      const [filePath, functionName] =
                        name.split("::");

                      return (
                        <div
                          key={name}
                          className="rounded-lg p-3"
                          style={{
                            backgroundColor: `${group.color}12`,
                          }}
                        >
                          <div className="flex items-center gap-2">
                            <Code2
                              size={16}
                              style={{
                                color: group.color,
                                flexShrink: 0,
                              }}
                            />

                            <code className="break-all text-sm">
                              {functionName ?? name}
                            </code>
                          </div>

                          {functionName && (
                            <p className="mt-2 break-all text-xs text-slate-400">
                              {filePath}
                            </p>
                          )}
                        </div>
                      );
                    })
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Affected functions */}

      <div className="rounded-xl border border-white/10 p-5">
        <div className="mb-4 flex items-center gap-2">
          <AlertTriangle
            size={20}
            className="text-amber-400"
          />

          <h3 className="font-semibold">
            Potentially Affected Functions
          </h3>

          <span className="rounded-full bg-amber-500/10 px-3 py-1 text-xs text-amber-400">
            {affectedFunctions.length}
          </span>
        </div>

        {affectedFunctions.length === 0 ? (
          <p className="text-sm text-slate-400">
            No downstream impact detected by static analysis.
          </p>
        ) : (
          <div className="max-h-80 space-y-2 overflow-y-auto">
            {affectedFunctions.map((item) => (
              <div
                key={item.function}
                className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-white/5 p-3"
              >
                <code className="break-all text-xs">
                  {item.function}
                </code>

                <span className="rounded-full bg-amber-500/10 px-3 py-1 text-xs text-amber-400">
                  {item.distance === 1
                    ? "Direct Impact"
                    : `Depth ${item.distance}`}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Skipped files */}

      {skippedFiles.length > 0 && (
        <div className="rounded-xl border border-amber-500/20 p-5">
          <h3 className="mb-3 font-semibold text-amber-400">
            Skipped Files ({skippedFiles.length})
          </h3>

          <div className="max-h-64 space-y-2 overflow-y-auto">
            {skippedFiles.map((file, index) => (
              <p
                key={index}
                className="break-all text-xs text-slate-400"
              >
                {typeof file === "string"
                  ? file
                  : `${file.file_path ?? file.path}: ${
                      file.reason ?? "Skipped"
                    }`}
              </p>
            ))}
          </div>
        </div>
      )}

      <p className="text-xs text-slate-400">
        Function changes and potential impacts are based on
        static Python analysis. Dynamic dependencies and
        unsupported files may not be fully captured.
      </p>
    </div>
  );
}