import { useMemo, useState } from "react";
import { useAgentStore } from "../store/useAgentStore";
import SecurityDashboard from "./SecurityDashboard";
import EvaluationDashboard from "./EvaluationDashboard";
import MCPDashboard from "./MCPDashboard";
import MemoryTimeline from "./MemoryTimeline";
import AgentRunSummary from "./AgentRunSummary";
import AgentFlowVisualizer from "./AgentFlowVisualizer";

export default function ObservatoryDashboard() {
  const eventStreamStatus = useAgentStore((state) => state.eventStreamStatus);
  const events = useAgentStore((state) => state.events);
  const agents = useAgentStore((state) => state.agents);
  const mcpCalls = useAgentStore((state) => state.mcpCalls);
  const executionTrace = useAgentStore((state) => state.executionTrace);

  const metrics = useMemo(() => {
    const totalLatency = events.reduce((sum, event) => sum + (event.latency_ms || event.details?.latency_ms || 0), 0);
    const totalTokens = events.reduce((sum, event) => sum + (event.tokens_used || 0), 0);
    const errorCount = events.filter((event) => event.error_message || event.event_type === "security_event").length;
    const activeAgents = agents.filter((agent) => agent.status === "active" || agent.status === "evaluated").length;

    return {
      totalEvents: events.length,
      avgLatency: events.length ? Math.round(totalLatency / events.length) : 0,
      totalTokens,
      errorCount,
      activeAgents,
    };
  }, [events, agents]);

  const [demoLoading, setDemoLoading] = useState(false);

  const triggerDemo = async (scenario) => {
    setDemoLoading(true);
    try {
      await fetch("http://localhost:8000/api/demo/trigger", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scenario })
      });
    } catch (e) {
      console.error("Demo trigger failed", e);
    }
    setDemoLoading(false);
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "16px", flexWrap: "wrap" }}>
        <div>
          <h2 style={{ margin: 0, fontSize: "1.5rem", fontWeight: 700 }}>AGENT OBSERVATORY</h2>
          <p style={{ margin: "4px 0 0 0", color: "var(--color-text-muted)", fontSize: "0.85rem" }}>
            Centralized agent telemetry, security signals, tool usage, and evaluation summaries.
          </p>
        </div>

        <div style={{ display: "flex", gap: "10px", flexWrap: "wrap", alignItems: "center" }}>
          <span style={{ fontSize: "0.8rem", padding: "8px 12px", background: eventStreamStatus === "connected" ? "rgba(16, 185, 129, 0.12)" : "rgba(244, 63, 94, 0.1)", color: eventStreamStatus === "connected" ? "var(--accent-emerald)" : "var(--accent-rose)", borderRadius: "999px", border: `1px solid ${eventStreamStatus === "connected" ? "rgba(16, 185, 129, 0.2)" : "rgba(244, 63, 94, 0.2)"}` }}>
            {eventStreamStatus === "connected" ? "LIVE STREAMING" : "STREAM DISCONNECTED"}
          </span>
          <span style={{ fontSize: "0.8rem", color: "var(--color-text-muted)" }}>{events.length} events received</span>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))", gap: "16px" }}>
        {[
          { label: "Live Events", value: metrics.totalEvents, accent: "var(--accent-purple)" },
          { label: "Avg Latency", value: `${metrics.avgLatency}ms`, accent: "var(--accent-cyan)" },
          { label: "Total Tokens", value: metrics.totalTokens.toLocaleString(), accent: "var(--accent-emerald)" },
          { label: "Security Alerts", value: metrics.errorCount, accent: "var(--accent-rose)" },
          { label: "Active Agents", value: metrics.activeAgents, accent: "var(--accent-purple)" },
          { label: "MCP Calls", value: mcpCalls.length, accent: "var(--accent-orange)" },
        ].map((metric) => (
          <div key={metric.label} className="glass-panel" style={{ padding: "18px", display: "flex", flexDirection: "column", gap: "10px" }}>
            <span style={{ fontSize: "0.8rem", color: "var(--color-text-muted)", fontWeight: 600 }}>{metric.label}</span>
            <span style={{ fontSize: "1.65rem", fontWeight: 700, color: metric.accent }}>{metric.value}</span>
          </div>
        ))}
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1.3fr 0.9fr", gap: "20px" }}>
        <div style={{ display: "grid", gap: "20px" }}>
          <AgentRunSummary />
          <SecurityDashboard />
          <EvaluationDashboard />
        </div>

        <div style={{ display: "grid", gap: "20px" }}>
          <AgentFlowVisualizer trace={executionTrace.slice(0, 8)} />
          <MCPDashboard />
          <MemoryTimeline />
        </div>
      </div>
    </div>
  );
}
