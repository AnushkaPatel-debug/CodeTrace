import axios from "axios";

// Shared API configuration
const api = axios.create({
  baseURL: "/api/v1",
  timeout: 150000,
  headers: {
    "Content-Type": "application/json",
  },
});

// Fast deterministic analysis
export async function runAnalysis({
  filePath,
  base,
  target,
  testSource,
}) {
  const response = await api.post("/complete-report", {
    file_path: filePath,
    base: base,
    target: target,
    test_source: testSource,
  });

  return response.data.report;
}

// Independent AI explanation
export async function generateAIExplanation(report) {
  const response = await api.post("/ai-explanation", {
    report: report,
  });

  return response.data.ai_explanation;
}