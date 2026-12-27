import { useState, useRef, useEffect } from "react";

import {
  GitFork,
  GitBranch,
  GitCompare,
  Search,
  LoaderCircle,
  Info,
} from "lucide-react";

import { runAnalysis } from "../../services/api";

export default function AnalyzeCode({ onAnalysisComplete }) {

  const [repositoryUrl, setRepositoryUrl] = useState("");
  const [base, setBase] = useState("HEAD~1");
  const [target, setTarget] = useState("HEAD");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const requestInProgress = useRef(false);
  const mounted = useRef(true);

  useEffect(() => {

    mounted.current = true;

    return () => {
      mounted.current = false;
    };

  }, []);

  // Execute repository analysis
  async function handleAnalyze(event) {

    event.preventDefault();

    if (requestInProgress.current) return;

    setError("");
    setLoading(true);

    requestInProgress.current = true;

    try {

      const result = await runAnalysis({
        repositoryUrl: repositoryUrl.trim(),
        base: base.trim(),
        target: target.trim(),
      });

      if (mounted.current) {
        onAnalysisComplete(result);
      }

    } catch (error) {

      if (!mounted.current) return;

      const detail = error.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : Array.isArray(detail)
            ? detail.map((item) => item.msg).join("; ")
            : error.message || "Repository analysis failed."
      );

    } finally {

      requestInProgress.current = false;

      if (mounted.current) {
        setLoading(false);
      }
    }
  }

  const inputStyle =
    "mt-2 w-full rounded-xl border border-white/15 bg-slate-500/5 px-4 py-3 text-sm outline-none focus:border-violet-400 disabled:opacity-60";

  return (
    <div className="mx-auto max-w-4xl space-y-6">

      <form
        onSubmit={handleAnalyze}
        className="glass-panel space-y-6 p-6 md:p-8"
      >

        {/* Header */}
        <div className="flex items-start gap-4">

          <div className="rounded-xl bg-violet-500/15 p-3 text-violet-400">
            <GitFork size={26} />
          </div>

          <div>

            <h2 className="text-xl font-semibold">
              Analyze GitHub Repository
            </h2>

            <p className="mt-1 text-sm text-slate-400">
              Compare Git commits and discover their impact
              across an entire Python repository.
            </p>

          </div>

        </div>

        {/* GitHub URL */}
        <label className="block text-sm font-medium">

          Repository URL

          <input
            required
            disabled={loading}
            maxLength={250}
            className={inputStyle}
            placeholder="https://github.com/owner/repository"
            value={repositoryUrl}
            onChange={(e) =>
              setRepositoryUrl(e.target.value)
            }
          />

        </label>

        {/* Git revisions */}
        <div className="grid gap-5 sm:grid-cols-2">

          <label className="block text-sm font-medium">

            <span className="flex items-center gap-2">
              <GitBranch size={16} />
              Base Revision
            </span>

            <input
              required
              disabled={loading}
              maxLength={200}
              className={inputStyle}
              value={base}
              onChange={(e) => setBase(e.target.value)}
            />

            <span className="mt-2 block text-xs text-slate-400">
              HEAD~1 means the first parent of the selected target.
            </span>

          </label>

          <label className="block text-sm font-medium">

            <span className="flex items-center gap-2">
              <GitCompare size={16} />
              Target Revision
            </span>

            <input
              required
              disabled={loading}
              maxLength={200}
              className={inputStyle}
              value={target}
              onChange={(e) => setTarget(e.target.value)}
            />

            <span className="mt-2 block text-xs text-slate-400">
              HEAD, branch name, tag reference or commit SHA.
            </span>

          </label>

        </div>

        {/* Information */}
        <div className="flex items-start gap-3 rounded-xl border border-violet-500/20 bg-violet-500/5 p-4 text-sm text-slate-400">

          <Info
            size={19}
            className="shrink-0 text-violet-400"
          />

          <p>
            CodeTrace performs static analysis of public Python
            repositories and automatically discovers regression
            tests without executing repository code.
          </p>

        </div>

        {/* Errors */}
        {error && (
          <p
            role="alert"
            className="rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400"
          >
            {error}
          </p>
        )}

        {/* Loading status */}
        {loading && (
          <p
            role="status"
            className="text-sm text-violet-400"
          >
            Fetching Git commits and analyzing repository
            dependencies. Please wait...
          </p>
        )}

        {/* Submit button */}
        <button
          type="submit"
          disabled={loading}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-5 py-3 font-semibold text-white hover:brightness-110 disabled:opacity-50"
        >

          {loading ? (
            <LoaderCircle size={19} className="animate-spin" />
          ) : (
            <Search size={19} />
          )}

          {loading
            ? "Analyzing Repository..."
            : "Analyze Repository"}

        </button>

      </form>

    </div>
  );
}