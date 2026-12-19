import axios from "axios";

// Create a reusable API client
const api = axios.create({
  baseURL: "/api/v1",
  timeout: 150000,
  headers: {
    "Content-Type": "application/json",
  },
});

// Request an intelligent analysis report
export async function runAnalysis({
  filePath,
  base,
  target,
  testSource,
}) {
  const response = await api.post("/intelligent-report", {
    file_path: filePath,
    base: base,
    target: target,
    test_source: testSource,
  });

  return response.data.report;
}