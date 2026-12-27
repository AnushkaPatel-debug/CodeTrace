import {
    Sparkles,
    Bot,
    ShieldCheck,
    Info,
  } from "lucide-react";
  
  export default function AIInsights({
    ai,
    loading = false,
    error = "",
  }) {
  
    // Display loading state while Ollama generates insights
    if (loading) {
      return (
        <div
          className="glass-panel p-6"
          role="status"
        >
  
          <div className="flex items-center gap-4">
  
            <div className="h-10 w-10 shrink-0 animate-spin rounded-full border-2 border-violet-500/20 border-t-violet-500" />
  
            <div>
              <h2 className="text-xl font-semibold">
                Generating AI Insights
              </h2>
  
              <p className="mt-2 text-sm text-slate-400">
                Your code analysis is ready. AI is preparing
                a detailed explanation of the results.
              </p>
            </div>
  
          </div>
  
          {/* Animated skeleton placeholders */}
          <div className="mt-6 animate-pulse space-y-3">
            <div className="h-3 w-full rounded bg-violet-500/10" />
            <div className="h-3 w-4/5 rounded bg-violet-500/10" />
            <div className="h-3 w-3/5 rounded bg-violet-500/10" />
          </div>
  
          <p className="mt-5 text-xs text-violet-400">
            You can continue exploring your dashboard.
          </p>
  
        </div>
      );
    }
  
    // Display AI errors independently
    if (error) {
      return (
        <div className="glass-panel p-6" role="alert">
  
          <h2 className="text-xl font-semibold">
            AI Insights Unavailable
          </h2>
  
          <p className="mt-3 text-sm text-red-400">
            {error}
          </p>
  
          <p className="mt-2 text-sm text-slate-400">
            Your static analysis results remain available.
          </p>
  
        </div>
      );
    }
  
    // Empty state before analysis
    if (!ai) {
      return (
        <div className="glass-panel p-8 text-center">
          <p className="text-slate-400">
            Run an analysis to generate AI insights.
          </p>
        </div>
      );
    }
  
    // Check whether the LLM generated the explanation
    const isAI = ai.source === "llm";
  
    const isValidated = ai.validation?.valid === true;
  
    return (
      <div className="glass-panel space-y-6 p-6">
  
        {/* Heading */}
        <div className="flex items-center gap-3">
  
          <Sparkles
            size={26}
            className="text-violet-400"
          />
  
          <div>
            <h2 className="text-xl font-semibold">
              AI Insights
            </h2>
  
            <p className="text-sm text-slate-400">
              Intelligent explanation of code impact.
            </p>
          </div>
  
        </div>
  
        {/* Model information */}
        <div className="grid gap-4 sm:grid-cols-2">
  
          <div className="rounded-xl border border-white/10 p-4">
  
            <Bot
              size={22}
              className="mb-3 text-violet-400"
            />
  
            <p className="text-xs text-slate-400">
              Explanation Engine
            </p>
  
            <p className="mt-2 font-semibold">
              {isAI ? ai.model : "Deterministic Engine"}
            </p>
  
          </div>
  
          <div className="rounded-xl border border-white/10 p-4">
  
            <ShieldCheck
              size={22}
              className="mb-3 text-emerald-400"
            />
  
            <p className="text-xs text-slate-400">
              Validation Status
            </p>
  
            <p className="mt-2 font-semibold">
              {isAI
                ? isValidated
                  ? "Validation Passed"
                  : "Not Validated"
                : "Fallback Active"}
            </p>
  
          </div>
  
        </div>
  
        {/* Fallback notification */}
        {!isAI && (
          <div className="flex items-start gap-3 rounded-xl bg-yellow-500/10 p-4">
  
            <Info
              size={20}
              className="shrink-0 text-yellow-500"
            />
  
            <div>
              <p className="text-sm font-semibold text-yellow-500">
                Deterministic Fallback Active
              </p>
  
              <p className="mt-1 text-xs text-slate-400">
                {ai.reason || "AI explanation unavailable."}
              </p>
              {ai.validation_errors?.length > 0 && (
  <details className="mt-4">
    <summary className="cursor-pointer text-sm text-amber-400">
      View Validation Errors ({ai.validation_errors.length})
    </summary>

    <div className="mt-3 max-h-64 space-y-2 overflow-y-auto">
      {ai.validation_errors.map((error, index) => (
        <p
          key={index}
          className="break-all rounded-lg bg-red-500/5 p-2 text-xs text-red-400"
        >
          {error}
        </p>
      ))}
    </div>
  </details>
)}
            </div>
  
          </div>
        )}
  
        {/* Explanation */}
        <div className="rounded-xl border border-violet-500/20 bg-violet-500/5 p-6">
  
          <h3 className="mb-4 font-semibold text-violet-400">
            Analysis Explanation
          </h3>
  
          <div className="whitespace-pre-wrap break-words text-sm leading-8">
            {ai.explanation}
          </div>
  
        </div>
  
        {/* Limitation */}
        <p className="text-xs text-slate-400">
          Explanations are based on static analysis results.
          Automated validation does not guarantee complete
          factual accuracy.
        </p>
  
      </div>
    );
  }