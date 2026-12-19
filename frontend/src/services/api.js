import axios from "axios";
import { supabase } from "../lib/supabase";
// Detect public cloud deployment
export const PUBLIC_MODE =
  import.meta.env.VITE_PUBLIC_MODE === "true";

// Shared API configuration
const api = axios.create({
  baseURL: "/api/v1",
  timeout: 150000,
  headers: {
    "Content-Type": "application/json",
  },
});
// Attach authentication token to public API requests
api.interceptors.request.use(async (config) => {

  if (!PUBLIC_MODE) {
    return config;
  }

  const { data, error } = await supabase.auth.getSession();
  if (!supabase) {
    throw new Error("Authentication service not configured.");
  }




  if (error || !data.session?.access_token) {
    throw new Error("Please sign in to run analysis.");
  }

  config.headers.Authorization =
    `Bearer ${data.session.access_token}`;

  return config;
});
// Run analysis based on deployment mode
export async function runAnalysis({
  filePath,
  base,
  target,
  testSource,
}) {
  const endpoint = PUBLIC_MODE
    ? "/intelligent-report"
    : "/complete-report";

  const response = await api.post(endpoint, {
    file_path: filePath,
    base: base,
    target: target,
    test_source: testSource,
  });

  return response.data.report;
}

// Independent AI explanation for local mode
export async function generateAIExplanation(report) {
  const response = await api.post("/ai-explanation", {
    report: report,
  });

  return response.data.ai_explanation;
}