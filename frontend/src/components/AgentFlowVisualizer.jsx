import { Fragment } from "react";

export default function AgentFlowVisualizer({ trace }) {
  // If no trace is active, render a default skeleton workflow map
  const defaultTrace = [
    { sender: "User", receiver: "SecurityAgent", action: "SafetyCheckInput" },
    { sender: "Orchestrator", receiver: "MemoryAgent", action: "FetchContext" },
    { sender: "Orchestrator", receiver: "RouterClassifier", action: "ClassifyIntent" },
    { sender: "Orchestrator", receiver: "SkillAgent", action: "ExecuteAgentTask" },
    { sender: "SecurityAgent", receiver: "Orchestrator", action: "SanitizeOutput" },
    { sender: "Orchestrator", receiver: "EvaluationAgent", action: "EvaluateQuality" },
  ];

  const normalizeTraceNode = (node) => {
    if (!node) return { sender: "Unknown", receiver: "Unknown", action: "unknown" };
    return {
      sender: node.sender || node.agent || "User",
      receiver: node.receiver || node.details?.target_agent || node.agent || node.target || "Orchestrator",
      action: node.action || node.details?.action || node.type || "Execute",
    };
  };

  const activeTrace = trace && trace.length > 0 ? trace.map(normalizeTraceNode) : defaultTrace;

  // Render a beautiful pipeline map
  return (
    <div className="glass-panel" style={{
      padding: "20px",
      display: "flex",
      flexDirection: "column",
      gap: "12px"
    }}>
      <div style={{ display: "flex", alignItems: "center", gap: "8px", borderBottom: "1px solid var(--border-subtle)", paddingBottom: "10px", marginBottom: "8px" }}>
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--accent-purple)" strokeWidth="2.5">
          <circle cx="12" cy="12" r="3"/>
          <path d="M3 12h6m6 0h6M12 3v6m0 6v6"/>
        </svg>
        <span style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--color-text-muted)" }}>
          A2A EXECUTION GRAPH
        </span>
      </div>

      {/* Graphical SVG pipeline */}
      <div style={{ position: "relative", overflowX: "auto", padding: "10px 0" }}>
        <div style={{ display: "flex", alignItems: "center", minWidth: "600px", justifyContent: "space-between", position: "relative" }}>
          {activeTrace.map((node, index) => {
            const isLast = index === activeTrace.length - 1;
            const receiverName = node.receiver.replace("Agent", "");
            
            return (
              <Fragment key={index}>
                {/* Node Container */}
                <div style={{
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: "6px",
                  zIndex: 1,
                  position: "relative"
                }}>
                  {/* Glowing Dot */}
                  <div style={{
                    width: "36px",
                    height: "36px",
                    borderRadius: "50%",
                    background: "rgba(15, 17, 26, 0.9)",
                    border: trace ? "2px solid var(--accent-cyan)" : "1px solid var(--border-subtle)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    boxShadow: trace ? "0 0 12px var(--accent-cyan)" : "none",
                    transition: "all 0.3s ease"
                  }}>
                    {/* SVG Icon inside dot based on agent name */}
                    <span style={{ fontSize: "0.75rem", fontWeight: 700, color: trace ? "var(--accent-cyan)" : "var(--color-text-muted)" }}>
                      {receiverName[0]}
                    </span>
                  </div>

                  {/* Node Label */}
                  <span style={{ fontSize: "0.75rem", fontWeight: 600, color: trace ? "var(--color-text-main)" : "var(--color-text-muted)" }}>
                    {receiverName}
                  </span>

                  {/* Sub Action label */}
                  <span style={{ fontSize: "0.6rem", color: "var(--accent-purple)" }}>
                    {node.action}
                  </span>
                </div>

                {/* Connecting Line */}
                {!isLast && (
                  <div style={{
                    flex: 1,
                    height: "2px",
                    background: trace ? "linear-gradient(to right, var(--accent-cyan), var(--accent-purple))" : "rgba(255, 255, 255, 0.05)",
                    boxShadow: trace ? "0 0 4px var(--accent-cyan)" : "none",
                    margin: "0 -8px",
                    transform: "translateY(-16px)",
                    transition: "all 0.3s ease"
                  }} />
                )}
              </Fragment>
            );
          })}
        </div>
      </div>
      
      {/* Footer descriptor */}
      <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)", display: "flex", gap: "10px", marginTop: "8px" }}>
        <span>Active Session Tracer logs: </span>
        <span style={{ fontFamily: "var(--font-mono)", color: "var(--accent-cyan)" }}>
          {trace ? "LIVE TELEMETRY STREAM ACTIVE" : "No active execution log"}
        </span>
      </div>
    </div>
  );
}
