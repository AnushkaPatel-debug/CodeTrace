import { useState, useEffect } from "react";
import Editor from "@monaco-editor/react";
import { runAnalysis } from "../../services/api";

import {
  Code2,
  GitBranch,
  FileCode2,
  FlaskConical,
  Play,
  RotateCcw,
  Sparkles,
} from "lucide-react";

// Sample Python test source
const sampleTests = `def test_payment():
    payment()

def test_checkout():
    checkout()

def test_place_order():
    place_order()

def test_refund():
    refund()
`;

export default function AnalyzeCode({ onAnalysisComplete }) {

  // Restore previously saved analysis inputs
const [filePath, setFilePath] = useState(
    () => localStorage.getItem("codetrace_filePath") ?? ""
  );
  
  const [base, setBase] = useState(
    () => localStorage.getItem("codetrace_base") ?? "HEAD~1"
  );
  
  const [target, setTarget] = useState(
    () => localStorage.getItem("codetrace_target") ?? "HEAD"
  );
  
  const [testSource, setTestSource] = useState(
    () => localStorage.getItem("codetrace_testSource") ?? ""
  );
  
  const [message, setMessage] = useState("");
const [loading, setLoading] = useState(false);
const [report, setReport] = useState(null);
  
  // Automatically save inputs whenever they change
  useEffect(() => {
    localStorage.setItem("codetrace_filePath", filePath);
    localStorage.setItem("codetrace_base", base);
    localStorage.setItem("codetrace_target", target);
    localStorage.setItem("codetrace_testSource", testSource);
  }, [filePath, base, target, testSource]);

  // Load sample analysis inputs
  function loadSample() {
    setFilePath("sample.py");
    setBase("HEAD~1");
    setTarget("HEAD");
    setTestSource(sampleTests);
    setMessage("");
  }

  // Reset all inputs
  function resetForm() {
    setFilePath("");
    setBase("HEAD~1");
    setTarget("HEAD");
    setTestSource("");
    setMessage("");
  }

  // Validate analysis inputs
  async function handleAnalyze(event) {
    event.preventDefault();
  
    if (loading) return;
  
    setMessage("");
    setReport(null);
  
    // Validate file path
    if (!filePath.trim().endsWith(".py")) {
      setMessage("Please enter a valid Python file path.");
      return;
    }
  
    // Validate Git revisions
    if (!base.trim() || !target.trim()) {
      setMessage("Both Git revisions are required.");
      return;
    }
  
    // Validate test source
    if (!testSource.trim()) {
      setMessage("Please provide Python test source.");
      return;
    }
  
    try {
      setLoading(true);
      setMessage("Analyzing code changes...");
  
      // Call FastAPI backend
      const result = await runAnalysis({
        filePath: filePath.trim(),
        base: base.trim(),
        target: target.trim(),
        testSource,
      });
  
      setReport(result);
  
      console.log("Analysis Report:", result);
  
      setMessage("Analysis completed successfully!");

// Share results with the entire workspace
onAnalysisComplete(result);
      // Share results with the entire workspace
      onAnalysisComplete(result);
  
    } catch (error) {
      const detail = error.response?.data?.detail;
  
      const errorMessage =
        typeof detail === "string"
          ? detail
          : detail?.message ||
            error.message ||
            "Analysis failed.";
  
      setMessage(errorMessage);
  
      console.error("Analysis Error:", error);
  
    } finally {
      setLoading(false);
    }
  }

  const inputStyle =
    "mt-2 w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none transition focus:border-violet-500";

  return (
    <form
      onSubmit={handleAnalyze}
      className="space-y-6"
    >

      {/* Analysis configuration */}
      <div className="glass-panel p-6">

        <div className="mb-6 flex flex-wrap items-center justify-between gap-4">

          <div className="flex items-center gap-3">
            <GitBranch
              size={24}
              className="text-violet-400"
            />

            <h2 className="text-lg font-semibold">
              Analysis Configuration
            </h2>
          </div>

          <button
            type="button"
            onClick={loadSample}
            className="flex items-center gap-2 rounded-lg border border-violet-500/20 bg-violet-500/10 px-4 py-2 text-sm text-violet-300 hover:bg-violet-500/20"
          >
            <Sparkles size={16} />
            Load Sample
          </button>

        </div>

        {/* Python file path */}
        <label className="block">

          <span className="flex items-center gap-2 text-sm text-slate-300">
            <FileCode2 size={16} />
            Python File Path
          </span>

          <input
            type="text"
            value={filePath}
            onChange={(e) => setFilePath(e.target.value)}
            placeholder="e.g. sample.py"
            className={inputStyle}
            required
          />

        </label>

        <p className="mt-2 text-xs text-slate-500">
          Enter a file path relative to the configured Git repository.
        </p>

        {/* Git revisions */}
        <div className="mt-6 grid gap-5 md:grid-cols-2">

          <label>
            <span className="text-sm text-slate-300">
              Base Revision
            </span>

            <input
              value={base}
              onChange={(e) => setBase(e.target.value)}
              placeholder="HEAD~1"
              className={inputStyle}
              required
            />
          </label>

          <label>
            <span className="text-sm text-slate-300">
              Target Revision
            </span>

            <input
              value={target}
              onChange={(e) => setTarget(e.target.value)}
              placeholder="HEAD"
              className={inputStyle}
              required
            />
          </label>

        </div>

      </div>

      {/* Monaco code editor */}
      <div className="glass-panel overflow-hidden">

        <div className="flex items-center justify-between border-b border-white/10 p-5">

          <div className="flex items-center gap-3">

            <FlaskConical
              size={22}
              className="text-teal-400"
            />

            <div>
              <h2 className="font-semibold">
                Test Source
              </h2>

              <p className="mt-1 text-xs text-slate-400">
                Provide your Python regression tests
              </p>
            </div>

          </div>

          <span className="flex items-center gap-2 text-xs text-slate-400">
            <Code2 size={15} />
            Python
          </span>

        </div>

        <Editor
          height="350px"
          defaultLanguage="python"
          theme="vs-dark"
          value={testSource}
          onChange={(value) => setTestSource(value ?? "")}
          options={{
            fontSize: 14,
            fontFamily: "JetBrains Mono, monospace",
            minimap: { enabled: false },
            automaticLayout: true,
            scrollBeyondLastLine: false,
            lineNumbers: "on",
            tabSize: 4,
            wordWrap: "on",
            padding: { top: 16 },
            smoothScrolling: true,
            scrollbar: {
              alwaysConsumeMouseWheel: false,
            },
          }}
        />

      </div>

      {/* Analysis controls */}
      <div className="flex flex-wrap items-center justify-between gap-4">

        <button
          type="button"
          onClick={resetForm}
          className="flex items-center gap-2 rounded-xl border border-white/10 px-5 py-3 text-sm text-slate-400 hover:bg-white/5"
        >
          <RotateCcw size={17} />
          Reset
        </button>

        <button
  type="submit"
  disabled={loading}
  className="flex items-center justify-center gap-2 rounded-xl bg-violet-600 px-6 py-3 text-sm font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
>
  {loading ? (
    <>
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
      Analyzing...
    </>
  ) : (
    <>
      <Play size={18} />
      Run Analysis
    </>
  )}
</button>

      </div>

        {/* Temporary backend report for testing */}
  {report && (
    <div className="glass-panel p-6">
      <h2 className="mb-4 text-lg font-semibold">
        Analysis Results
      </h2>

      <pre className="max-h-[500px] overflow-auto whitespace-pre-wrap text-sm">
        {JSON.stringify(report, null, 2)}
      </pre>
    </div>
  )}

</form>
  );
}