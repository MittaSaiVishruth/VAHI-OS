import { useMemo, useEffect, useState } from "react";
import { useAgentStore } from "../store/useAgentStore";

export default function EvaluationDashboard() {
  const evaluations = useAgentStore((state) => state.evaluations);
  const [dashboardStats, setDashboardStats] = useState(null);
  const [loading, setLoading] = useState(false);

  // Fetch dashboard stats from backend
  useEffect(() => {
    const fetchStats = async () => {
      try {
        setLoading(true);
        const res = await fetch("http://localhost:8000/api/evaluations?limit=50");
        if (res.ok) {
          const data = await res.json();
          setDashboardStats(data);
        }
      } catch (err) {
        console.error("Error fetching evaluation stats:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
    // Poll every 5 seconds for fresh stats
    const interval = setInterval(fetchStats, 5000);
    return () => clearInterval(interval);
  }, []);

  const score = useMemo(() => {
    if (dashboardStats?.stats) {
      return Math.round(dashboardStats.stats.overall_score * 100);
    }
    if (evaluations.length === 0) return 0;
    const avg = evaluations.reduce((sum, e) => sum + (e.details?.accuracy ?? e.accuracy ?? 0), 0) / evaluations.length;
    return Math.round(avg * 100);
  }, [dashboardStats, evaluations]);

  const stats = dashboardStats?.stats || {};
  const latest = evaluations[0] || dashboardStats?.records?.[0] || {};

  return (
    <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "18px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h3 style={{ margin: 0, fontSize: "1.2rem", fontWeight: 700 }}>EVALUATION DASHBOARD</h3>
          <p style={{ margin: "4px 0 0 0", color: "var(--color-text-muted)", fontSize: "0.85rem" }}>
            Live quality grading for agent responses and tool usage.
          </p>
        </div>
        <span style={{ fontSize: "0.75rem", color: "var(--accent-purple)" }}>
          {stats.total_evaluations || evaluations.length || 0} records {loading && "↻"}
        </span>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))", gap: "12px" }}>
        {[
          { 
            label: "Response Accuracy", 
            value: stats.avg_accuracy ?? (latest.details?.accuracy ?? latest.accuracy ?? 0),
            key: "accuracy"
          },
          { 
            label: "Tool Usage Score", 
            value: stats.avg_tool_success_rate ?? (latest.details?.tool_success_rate ?? latest.tool_success_rate ?? 0),
            key: "tool_success"
          },
          { 
            label: "Hallucination Safety", 
            value: 1 - (stats.avg_hallucination_rate ?? (latest.details?.hallucination_rate ?? latest.hallucination_rate ?? 0)),
            key: "hallucination"
          },
          { 
            label: "Overall Score", 
            value: score / 100,
            key: "overall"
          },
        ].map((metric) => (
          <div key={metric.key} style={{ background: "rgba(255, 255, 255, 0.03)", padding: "14px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
            <span style={{ display: "block", fontSize: "0.75rem", color: "var(--color-text-muted)", marginBottom: "8px" }}>{metric.label}</span>
            <span style={{ fontSize: "1.6rem", fontWeight: 700, color: "var(--accent-cyan)" }}>{Math.round(Math.max(0, Math.min(1, metric.value)) * 100)}%</span>
          </div>
        ))}
      </div>

      <div style={{ background: "rgba(255,255,255,0.04)", padding: "16px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "10px", fontSize: "0.85rem", fontWeight: 700 }}>
          <span>Overall Evaluation Score</span>
          <span>{score}%</span>
        </div>
        <div style={{ height: "10px", width: "100%", background: "rgba(255,255,255,0.06)", borderRadius: "999px" }}>
          <div style={{ width: `${score}%`, height: "100%", borderRadius: "999px", background: score > 70 ? "var(--accent-emerald)" : score > 50 ? "var(--accent-orange)" : "var(--accent-rose)" }} />
        </div>
      </div>

      {latest.notes && (
        <div style={{ background: "rgba(255,255,255,0.02)", padding: "12px", borderRadius: "8px", border: "1px solid rgba(255,255,255,0.05)", fontSize: "0.8rem", color: "var(--color-text-muted)" }}>
          <span style={{ fontWeight: 600, color: "var(--accent-purple)" }}>Latest Note:</span> {latest.notes}
        </div>
      )}
    </div>
  );
}
