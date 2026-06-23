import { useMemo } from "react";
import { useAgentStore } from "../store/useAgentStore";

export default function SecurityDashboard() {
  const securityEvents = useAgentStore((state) => state.securityEvents);
  const eventStreamStatus = useAgentStore((state) => state.eventStreamStatus);

  const blockedCount = useMemo(() => securityEvents.filter((e) => e.action === "PromptInjectionBlock").length, [securityEvents]);
  const unsafeCount = useMemo(() => securityEvents.filter((e) => e.action === "AccessControlVerify" && e.details?.authorized === false).length, [securityEvents]);
  const permissionRequests = useMemo(() => securityEvents.filter((e) => e.action === "AccessControlVerify").length, [securityEvents]);
  const violations = useMemo(() => securityEvents.filter((e) => e.event_type === "security_event").length, [securityEvents]);
  const score = useMemo(() => Math.max(0, 100 - blockedCount * 10 - unsafeCount * 15), [blockedCount, unsafeCount]);

  return (
    <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "18px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h3 style={{ margin: 0, fontSize: "1.2rem", fontWeight: 700 }}>SECURITY DASHBOARD</h3>
          <p style={{ margin: "4px 0 0 0", color: "var(--color-text-muted)", fontSize: "0.85rem" }}>
            Guardrail events and policy telemetry in real time.
          </p>
        </div>
        <span style={{ fontSize: "0.75rem", color: eventStreamStatus === "connected" ? "var(--accent-emerald)" : "var(--accent-rose)" }}>
          {eventStreamStatus === "connected" ? "Live" : "Disconnected"}
        </span>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(2, minmax(0, 1fr))", gap: "12px" }}>
        {[
          { label: "Prompt Injections Blocked", value: blockedCount, accent: "var(--accent-rose)" },
          { label: "Unsafe Actions Prevented", value: unsafeCount, accent: "var(--accent-purple)" },
          { label: "Permission Requests", value: permissionRequests, accent: "var(--accent-cyan)" },
          { label: "MCP Violations", value: violations, accent: "var(--accent-orange)" }
        ].map((metric) => (
          <div key={metric.label} style={{ background: "rgba(255, 255, 255, 0.03)", padding: "14px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
            <span style={{ display: "block", fontSize: "0.75rem", color: "var(--color-text-muted)", marginBottom: "8px" }}>{metric.label}</span>
            <span style={{ fontSize: "1.6rem", fontWeight: 700, color: metric.accent }}>{metric.value}</span>
          </div>
        ))}
      </div>

      <div style={{ background: "rgba(255,255,255,0.04)", padding: "16px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "10px", fontSize: "0.85rem", fontWeight: 700 }}>
          <span>Security Score</span>
          <span>{score}%</span>
        </div>
        <div style={{ height: "10px", width: "100%", background: "rgba(255,255,255,0.06)", borderRadius: "999px" }}>
          <div style={{ width: `${score}%`, height: "100%", borderRadius: "999px", background: score > 70 ? "var(--accent-emerald)" : "var(--accent-rose)" }} />
        </div>
      </div>
    </div>
  );
}
