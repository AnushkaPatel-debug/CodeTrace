import { supabase } from "../lib/supabase";

// Save completed analysis
export async function saveAnalysis(userId, report) {
  const { error } = await supabase
    .from("analysis_history")
    .insert({
      user_id: userId,
      report: report,
    });

  if (error) throw error;
}

// Fetch the user's latest 20 analyses
export async function getAnalysisHistory() {
  const { data, error } = await supabase
    .from("analysis_history")
    .select("id, created_at, report")
    .order("created_at", { ascending: false })
    .limit(20);

  if (error) throw error;

  return data;
}

// Delete a saved analysis
export async function deleteAnalysis(id) {
  const { error } = await supabase
    .from("analysis_history")
    .delete()
    .eq("id", id);

  if (error) throw error;
}