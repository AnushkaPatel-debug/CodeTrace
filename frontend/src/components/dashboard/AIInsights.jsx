import {
    Sparkles,
    Bot,
    ShieldCheck,
    Info,
  } from "lucide-react";
  
  export default function AIInsights({ ai }) {
  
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