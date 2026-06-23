import { useMemo } from "react";
import { useAgentStore } from "../store/useAgentStore";

export default function AgentRunSummary() {
  const agents = useAgentStore((state) => state.agents);
  const executionTrace = useAgentStore((state) => state.executionTrace);

  const activeAgents = useMemo(() => agents.filter((agent) => agent.status === "active" || agent.status === "evaluated"), [agents]);

  return (
    <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "18px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h3 style={{ margin: 0, fontSize: "1.2rem", fontWeight: 700 }}>AGENT OBSERVATORY SUMMARY</h3>
        <span style={{ fontSize: "0.75rem", color: "var(--accent-purple)" }}>{activeAgents.length} active agents</span>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "12px" }}>
        {agents.map((agent) => (
          <div key={agent.name} style={{ background: "rgba(255,255,255,0.03)", borderRadius: "14px", border: "1px solid var(--border-subtle)", padding: "14px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "10px" }}>
              <strong style={{ fontSize: "1rem" }}>{agent.name}</strong>
              <span style={{ color: agent.status === "active" ? "var(--accent-emerald)" : "var(--color-text-muted)", fontSize: "0.75rem" }}>{agent.status}</span>
            </div>
            <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)", lineHeight: 1.6 }}>
              <div>Last Action: {agent.lastAction}</div>
              <div>Success Rate: {Math.round((agent.successRate ?? 0) * 100)}%</div>
              <div>Duration: {agent.durationMs}ms</div>
              <div>Updated: {new Date(agent.lastSeen).toLocaleTimeString()}</div>
            </div>
          </div>
        ))}
      </div>

      <div style={{ background: "rgba(255,255,255,0.04)", padding: "14px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
        <div style={{ fontSize: "0.85rem", color: "var(--color-text-muted)", marginBottom: "10px" }}>Live execution path</div>
        <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
          {executionTrace.slice(0, 8).map((event, idx) => (
            <span key={`${event.timestamp}-${idx}`} style={{ padding: "6px 10px", borderRadius: "999px", background: "rgba(79,70,229,0.12)", color: "var(--accent-purple)", fontSize: "0.75rem" }}>
              {event.agent} → {event.action}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
