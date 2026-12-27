import axios from "axios";
import { supabase } from "../lib/supabase";

export const PUBLIC_MODE =
  import.meta.env.VITE_PUBLIC_MODE === "true";

const api = axios.create({
  baseURL: "/api/v1",
  timeout: 150000,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use(async (config) => {
  if (!PUBLIC_MODE) {
    return config;
  }

  if (!supabase) {
    throw new Error("Authentication service not configured.");
  }

  const { data, error } = await supabase.auth.getSession();

  if (error || !data.session?.access_token) {
    throw new Error("Please sign in to run analysis.");
  }

  config.headers.Authorization =
    `Bearer ${data.session.access_token}`;

  return config;
});

export async function runAnalysis({
  repositoryUrl,
  pullRequestUrl,
  base = "HEAD~1",
  target = "HEAD",
}) {

  const payload = pullRequestUrl !== undefined
    ? {
        pull_request_url: pullRequestUrl,
      }
    : {
        repository_url: repositoryUrl,
        base,
        target,
      };

  const response = await api.post(
    "/repository-report",
    payload
  );

  return response.data.report;
}

export async function generateAIExplanation(report) {
  if (PUBLIC_MODE) {
    if (!report?.report_id) {
      throw new Error(
        "Report unavailable. Please run a new analysis."
      );
    }

    const response = await api.post(
      "/repository-ai-explanation",
      {
        report_id: report.report_id,
      }
    );

    return response.data.ai_explanation;
  }

  const response = await api.post("/ai-explanation", {
    report,
  });

  return response.data.ai_explanation;
}