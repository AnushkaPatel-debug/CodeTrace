import { useEffect, useState } from "react";
import { History, Trash2, ArrowRight } from "lucide-react";

import {
  getAnalysisHistory,
  deleteAnalysis,
} from "../../services/history";

export default function AnalysisHistory({ onOpen }) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadHistory() {
    setLoading(true);
    setError("");

    try {
      setItems(await getAnalysisHistory());
    } catch {
      setError("Unable to load analysis history.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadHistory();
  }, []);

  async function handleDelete(id) {
    if (!window.confirm("Delete this analysis?")) return;

    try {
      await deleteAnalysis(id);

      setItems((previous) =>
        previous.filter((item) => item.id !== id)
      );
    } catch {
      setError("Unable to delete analysis.");
    }
  }

  return (
    <div className="space-y-6">

      <div className="flex items-center gap-3">
        <History className="text-violet-400" size={28} />

        <div>
          <h1 className="text-2xl font-bold">
            Analysis History
          </h1>

          <p className="text-sm text-slate-400">
            View your latest 20 saved analyses.
          </p>
        </div>
      </div>

      {error && (
        <p className="text-red-400">{error}</p>
      )}

      {loading ? (
        <p className="text-slate-400">Loading history...</p>
      ) : items.length === 0 ? (
        <div className="rounded-xl border border-white/10 p-10 text-center text-slate-400">
          No saved analyses yet.
        </div>
      ) : (
        items.map((item) => (
          <div
            key={item.id}
            className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-white/10 bg-white/5 p-5"
          >
            <div>
              <h3 className="font-semibold">
                {item.report?.file_path || "Code Analysis"}
              </h3>

              <p className="mt-1 text-sm text-slate-400">
                {new Date(item.created_at).toLocaleString()}
              </p>
            </div>

            <div className="flex items-center gap-3">

              <button
                onClick={() => onOpen(item.report)}
                className="flex items-center gap-2 rounded-lg bg-violet-600 px-4 py-2 text-sm text-white hover:bg-violet-500"
              >
                View Report
                <ArrowRight size={16} />
              </button>

              <button
                onClick={() => handleDelete(item.id)}
                aria-label="Delete analysis"
                className="rounded-lg border border-red-500/20 p-2 text-red-400 hover:bg-red-500/10"
              >
                <Trash2 size={18} />
              </button>

            </div>
          </div>
        ))
      )}

    </div>
  );
}