import { useMemo } from "react";
import { useAgentStore } from "../store/useAgentStore";

const serviceLabels = {
  gmail: "Gmail",
  calendar: "Calendar",
  github: "GitHub",
  filesystem: "Filesystem",
  web_search: "Search",
  youtube: "YouTube"
};

export default function MCPDashboard() {
  const mcpCalls = useAgentStore((state) => state.mcpCalls);

  const grouped = useMemo(() => {
    return mcpCalls.reduce((acc, call) => {
      const service = call.details?.service || "unknown";
      if (!acc[service]) acc[service] = { count: 0, last: call, latencies: [] };
      acc[service].count += 1;
      if (call.details?.latency_ms) acc[service].latencies.push(call.details.latency_ms);
      acc[service].last = call;
      return acc;
    }, {});
  }, [mcpCalls]);

  const rows = Object.entries(grouped).map(([service, data]) => ({
    service,
    label: serviceLabels[service] || service,
    callCount: data.count,
    lastAction: data.last.action,
    status: data.last.details?.status || "ok",
    avgLatency: data.latencies.length > 0 ? Math.round(data.latencies.reduce((sum, v) => sum + v, 0) / data.latencies.length) : 0,
  }));

  return (
    <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "18px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h3 style={{ margin: 0, fontSize: "1.2rem", fontWeight: 700 }}>MCP ACTIVITY PANEL</h3>
          <p style={{ margin: "4px 0 0 0", color: "var(--color-text-muted)", fontSize: "0.85rem" }}>
            Live tool integrations and API call telemetry.
          </p>
        </div>
        <span style={{ fontSize: "0.75rem", color: "var(--accent-cyan)" }}>{mcpCalls.length} calls</span>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "12px" }}>
        {rows.length === 0 ? (
          <div style={{ gridColumn: "1 / -1", color: "var(--color-text-muted)", padding: "14px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
            No MCP activity yet. Trigger an agent workflow to see live tool calls.
          </div>
        ) : rows.map((row) => (
          <div key={row.service} style={{ background: "rgba(255, 255, 255, 0.03)", padding: "14px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
            <span style={{ display: "block", fontSize: "0.75rem", color: "var(--color-text-muted)", marginBottom: "8px" }}>{row.label}</span>
            <span style={{ fontSize: "1.6rem", fontWeight: 700, color: "var(--accent-purple)" }}>{row.callCount}</span>
            <div style={{ marginTop: "10px", fontSize: "0.75rem", color: "var(--color-text-muted)", lineHeight: 1.6 }}>
              <div>Last Action: {row.lastAction}</div>
              <div>Status: {row.status}</div>
              <div>Latency: {row.avgLatency}ms</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
