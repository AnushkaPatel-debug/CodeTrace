import {
    GitCompare,
    Plus,
    Pencil,
    Trash2,
    Code2,
  } from "lucide-react";
  
  export default function GitChanges({ report }) {
  
    // Empty state before analysis
    if (!report) {
      return (
        <div className="glass-panel p-8 text-center">
          <p className="text-slate-400">
            Run an analysis to view Git changes.
          </p>
        </div>
      );
    }
  
    // Group functions by change type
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
      <div className="glass-panel p-6">
  
        {/* Section heading */}
        <div className="mb-6 flex items-center gap-3">
  
          <GitCompare
            size={24}
            className="text-violet-400"
          />
  
          <div>
            <h2 className="text-xl font-semibold">
              Git Changes
            </h2>
  
            <p className="text-sm text-slate-400">
              Function-level changes between Git revisions.
            </p>
          </div>
  
        </div>
  
        {/* Analyzed file */}
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-white/10 p-4">
  
          <code className="text-sm">
            {report.file_path}
          </code>
  
          <span className="rounded-full bg-violet-500/10 px-3 py-1 text-xs uppercase text-violet-400">
            {report.file_status}
          </span>
  
        </div>
  
        {/* Change categories */}
        <div className="grid gap-4 lg:grid-cols-3">
  
          {groups.map((group) => {
  
            const Icon = group.icon;
  
            return (
              <div
                key={group.title}
                className="rounded-xl border border-white/10 p-5"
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
  
                {/* Display changed function names */}
                <div className="space-y-2">
  
                  {group.functions.length === 0 ? (
  
                    <p className="text-xs text-slate-400">
                      No functions in this category.
                    </p>
  
                  ) : (
  
                    group.functions.map((name) => (
                      <div
                        key={name}
                        className="flex items-center gap-2 rounded-lg p-3"
                        style={{
                          backgroundColor: `${group.color}12`,
                        }}
                      >
  
                        <Code2
                          size={16}
                          style={{ color: group.color }}
                        />
  
                        <code className="break-all text-sm">
                          {name}()
                        </code>
  
                      </div>
                    ))
  
                  )}
  
                </div>
  
              </div>
            );
          })}
  
        </div>
  
      </div>
    );
  }