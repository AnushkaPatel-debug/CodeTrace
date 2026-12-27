import { useState, useRef, useEffect } from "react";

import {
  GitFork,
  GitBranch,
  GitCompare,
  GitPullRequest,
  Search,
  LoaderCircle,
  Info,
} from "lucide-react";

import { runAnalysis } from "../../services/api";

export default function AnalyzeCode({ onAnalysisComplete }) {

  const [mode, setMode] = useState("repository");

  const [repositoryUrl, setRepositoryUrl] = useState("");
  const [pullRequestUrl, setPullRequestUrl] = useState("");

  const [base, setBase] = useState("HEAD~1");
  const [target, setTarget] = useState("HEAD");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const requestInProgress = useRef(false);
  const mounted = useRef(true);

  const isPullRequest = mode === "pull_request";

  useEffect(() => {
    mounted.current = true;

    return () => {
      mounted.current = false;
    };
  }, []);

  function changeMode(nextMode) {
    setMode(nextMode);
    setError("");
  }

  // Execute the selected analysis mode

  async function handleAnalyze(event) {

    event.preventDefault();

    if (requestInProgress.current) return;

    setError("");
    setLoading(true);

    requestInProgress.current = true;

    try {

      const payload = isPullRequest
        ? {
            pullRequestUrl: pullRequestUrl.trim(),
          }
        : {
            repositoryUrl: repositoryUrl.trim(),
            base: base.trim(),
            target: target.trim(),
          };

      const result = await runAnalysis(payload);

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
            : error.message || "Analysis failed."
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

  const modeStyle = (active) =>
    `rounded-xl border p-5 text-left transition
    disabled:opacity-60 ${
      active
        ? "border-violet-500 bg-violet-500/10"
        : "border-white/10 hover:bg-white/5"
    }`;

  return (
    <div className="mx-auto max-w-4xl space-y-6">

      <form
        onSubmit={handleAnalyze}
        className="glass-panel space-y-6 p-6 md:p-8"
      >

        {/* Header */}

        <div className="flex items-start gap-4">

          <div className="rounded-xl bg-violet-500/15 p-3 text-violet-400">
            {isPullRequest
              ? <GitPullRequest size={26} />
              : <GitFork size={26} />}
          </div>

          <div>

            <h2 className="text-xl font-semibold">
              Analyze GitHub Code
            </h2>

            <p className="mt-1 text-sm text-slate-400">
              Discover the impact of changes across
              public Python repositories.
            </p>

          </div>

        </div>

        {/* Analysis mode */}

        <div className="grid gap-4 sm:grid-cols-2">

          <button
            type="button"
            disabled={loading}
            aria-pressed={mode === "repository"}
            onClick={() => changeMode("repository")}
            className={modeStyle(mode === "repository")}
          >

            <GitFork
              size={24}
              className="mb-3 text-violet-400"
            />

            <h3 className="font-semibold">
              Repository
            </h3>

            <p className="mt-1 text-xs text-slate-400">
              Compare two branches, tags or commits.
            </p>

          </button>

          <button
            type="button"
            disabled={loading}
            aria-pressed={isPullRequest}
            onClick={() => changeMode("pull_request")}
            className={modeStyle(isPullRequest)}
          >

            <GitPullRequest
              size={24}
              className="mb-3 text-violet-400"
            />

            <h3 className="font-semibold">
              Pull Request
            </h3>

            <p className="mt-1 text-xs text-slate-400">
              Analyze changes proposed in a GitHub PR.
            </p>

          </button>

        </div>

        {/* Pull request mode */}

        {isPullRequest ? (

          <div className="space-y-4">

            <label className="block text-sm font-medium">

              GitHub Pull Request URL

              <input
                type="url"
                required
                disabled={loading}
                maxLength={300}
                className={inputStyle}
                placeholder="https://github.com/owner/repository/pull/123"
                value={pullRequestUrl}
                onChange={(e) =>
                  setPullRequestUrl(e.target.value)
                }
              />

            </label>

            <div className="rounded-xl border border-violet-500/20 bg-violet-500/5 p-4 text-sm text-slate-400">

              <p className="mb-2 font-medium text-violet-400">
                Automatic revision detection
              </p>

              CodeTrace resolves the pull request's
              target commit and merge base automatically.

            </div>

          </div>

        ) : (

          <div className="space-y-5">

            {/* Repository URL */}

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
                  onChange={(e) =>
                    setBase(e.target.value)
                  }
                />

                <span className="mt-2 block text-xs text-slate-400">
                  HEAD~1 means the first parent of the
                  selected target.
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
                  onChange={(e) =>
                    setTarget(e.target.value)
                  }
                />

                <span className="mt-2 block text-xs text-slate-400">
                  HEAD, branch name, tag reference
                  or commit SHA.
                </span>

              </label>

            </div>

          </div>

        )}

        {/* Information */}

        <div className="flex items-start gap-3 rounded-xl border border-violet-500/20 bg-violet-500/5 p-4 text-sm text-slate-400">

          <Info
            size={19}
            className="shrink-0 text-violet-400"
          />

          <p>
            CodeTrace analyzes Python source code and
            discovers regression tests without executing
            repository code.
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

        {/* Loading */}

        {loading && (

          <p
            role="status"
            className="text-sm text-violet-400"
          >
            {isPullRequest
              ? "Resolving pull request and analyzing dependencies..."
              : "Fetching Git commits and analyzing dependencies..."}
          </p>

        )}

        {/* Submit button */}

        <button
          type="submit"
          disabled={loading}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-indigo-600 px-5 py-3 font-semibold text-white hover:brightness-110 disabled:opacity-50"
        >

          {loading ? (
            <LoaderCircle
              size={19}
              className="animate-spin"
            />
          ) : (
            <Search size={19} />
          )}

          {loading
            ? "Analyzing..."
            : isPullRequest
              ? "Analyze Pull Request"
              : "Analyze Repository"}

        </button>

      </form>

    </div>
  );
}