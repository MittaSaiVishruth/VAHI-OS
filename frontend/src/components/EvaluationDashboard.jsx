import { useMemo } from "react";
import { useAgentStore } from "../store/useAgentStore";

export default function EvaluationDashboard() {
  const evaluations = useAgentStore((state) => state.evaluations);

  const score = useMemo(() => {
    if (evaluations.length === 0) return 0;
    const avg = evaluations.reduce((sum, e) => sum + (e.details?.accuracy ?? e.accuracy ?? 0), 0) / evaluations.length;
    return Math.round(avg * 100);
  }, [evaluations]);

  const latest = evaluations[0] || {};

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
          {evaluations.length} records
        </span>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))", gap: "12px" }}>
        {[
          { label: "Response Accuracy", value: latest.details?.accuracy ?? latest.accuracy ?? 0 },
          { label: "Tool Usage Score", value: latest.details?.tool_success_rate ?? latest.tool_success_rate ?? 0 },
          { label: "Memory Recall Score", value: latest.details?.memory_recall_score ?? 0 },
          { label: "Hallucination Risk", value: latest.details ? 1 - (latest.details?.hallucination_rate ?? latest.hallucination_rate ?? 0) : 0 },
        ].map((metric) => (
          <div key={metric.label} style={{ background: "rgba(255, 255, 255, 0.03)", padding: "14px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
            <span style={{ display: "block", fontSize: "0.75rem", color: "var(--color-text-muted)", marginBottom: "8px" }}>{metric.label}</span>
            <span style={{ fontSize: "1.6rem", fontWeight: 700, color: "var(--accent-cyan)" }}>{Math.round(metric.value * 100)}%</span>
          </div>
        ))}
      </div>

      <div style={{ background: "rgba(255,255,255,0.04)", padding: "16px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "10px", fontSize: "0.85rem", fontWeight: 700 }}>
          <span>Overall Evaluation Score</span>
          <span>{score}%</span>
        </div>
        <div style={{ height: "10px", width: "100%", background: "rgba(255,255,255,0.06)", borderRadius: "999px" }}>
          <div style={{ width: `${score}%`, height: "100%", borderRadius: "999px", background: score > 70 ? "var(--accent-emerald)" : "var(--accent-rose)" }} />
        </div>
      </div>
    </div>
  );
}
