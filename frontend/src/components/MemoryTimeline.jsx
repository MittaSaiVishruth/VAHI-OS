import { useMemo } from "react";
import { useAgentStore } from "../store/useAgentStore";

export default function MemoryTimeline() {
  const memoryEvents = useAgentStore((state) => state.memoryEvents);

  const timeline = useMemo(() => {
    return memoryEvents
      .slice(0, 20)
      .map((event) => ({
        timestamp: event.timestamp,
        title: event.action,
        description: event.details ? JSON.stringify(event.details) : "Memory event recorded",
        type: event.action.includes("Write") ? "write" : "read",
      }))
      .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
  }, [memoryEvents]);

  return (
    <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "18px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h3 style={{ margin: 0, fontSize: "1.2rem", fontWeight: 700 }}>MEMORY TIMELINE</h3>
          <p style={{ margin: "4px 0 0 0", color: "var(--color-text-muted)", fontSize: "0.85rem" }}>
            Chronological log of memory reads and writes.
          </p>
        </div>
        <span style={{ fontSize: "0.75rem", color: "var(--accent-cyan)" }}>{timeline.length} events</span>
      </div>

      <div style={{ display: "grid", gap: "12px" }}>
        {timeline.length === 0 ? (
          <div style={{ color: "var(--color-text-muted)", padding: "14px", border: "1px solid var(--border-subtle)", borderRadius: "14px" }}>
            No memory activity yet. Agent memory calls will appear here in real time.
          </div>
        ) : timeline.map((item, idx) => (
          <div key={`${item.timestamp}-${idx}`} style={{ display: "flex", gap: "12px", alignItems: "flex-start", background: "rgba(255,255,255,0.03)", padding: "14px", borderRadius: "14px", border: "1px solid var(--border-subtle)" }}>
            <div style={{ minWidth: "10px", height: "10px", borderRadius: "50%", background: item.type === "write" ? "var(--accent-purple)" : "var(--accent-cyan)", marginTop: "6px" }} />
            <div style={{ display: "flex", flexDirection: "column", gap: "4px" }}>
              <span style={{ fontSize: "0.95rem", fontWeight: 700, color: "var(--color-text-main)" }}>{item.title}</span>
              <span style={{ fontSize: "0.75rem", color: "var(--color-text-muted)" }}>{new Date(item.timestamp).toLocaleString()}</span>
              <span style={{ fontSize: "0.75rem", color: "var(--color-text-muted)" }}>{item.description}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
