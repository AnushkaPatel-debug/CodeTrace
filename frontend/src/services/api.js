import axios from "axios";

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