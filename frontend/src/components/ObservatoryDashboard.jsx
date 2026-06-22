import { useState, useEffect, useCallback } from "react";

export default function ObservatoryDashboard({ backendUrl }) {
  const [logs, setLogs] = useState([]);
  const [evalLogs, setEvalLogs] = useState([]);
  const [metrics, setMetrics] = useState({
    totalCalls: 0,
    avgLatency: 0,
    totalTokens: 0,
    errorCount: 0
  });

  const calculateMetrics = useCallback((logArray) => {
    if (!logArray || logArray.length === 0) return;
    
    const total = logArray.length;
    let sumLatency = 0;
    let sumTokens = 0;
    let errors = 0;
    
    logArray.forEach((log) => {
      sumLatency += log.latency_ms || 0;
      sumTokens += log.tokens_used || 0;
      if (log.error_message) {
        errors += 1;
      }
    });

    setMetrics({
      totalCalls: total,
      avgLatency: total > 0 ? Math.round(sumLatency / total) : 0,
      totalTokens: sumTokens,
      errorCount: errors
    });
  }, []);

  const fetchLogs = useCallback(async () => {
    try {
      const res = await fetch(`${backendUrl}/api/telemetry?limit=50`);
      const data = await res.json();
      setLogs(data);
      calculateMetrics(data);
    } catch (err) {
      console.error("Fetch telemetry logs error:", err);
    }
  }, [backendUrl, calculateMetrics]);

  const fetchEvaluations = useCallback(async () => {
    try {
      const res = await fetch(`${backendUrl}/api/evaluations?limit=30`);
      const data = await res.json();
      setEvalLogs(data);
    } catch (err) {
      console.error("Fetch evaluation logs error:", err);
    }
  }, [backendUrl]);

  // Fetch initial logs and configure SSE Stream
  useEffect(() => {
    const loadData = async () => {
      await fetchLogs();
      await fetchEvaluations();
    };
    loadData();

    // Setup Server-Sent Events for Live Telemetry
    const sse = new EventSource(`${backendUrl}/api/stream`);
    
    sse.onmessage = (event) => {
      try {
        const newLog = JSON.parse(event.data);
        setLogs((prev) => {
          // Prepend new log
          const updated = [newLog, ...prev];
          calculateMetrics(updated);
          return updated;
        });
      } catch (err) {
        console.error("SSE parse error:", err);
      }
    };

    sse.onerror = (err) => {
      console.error("SSE connection closed or failed. Retrying...", err);
    };

    return () => {
      sse.close();
    };
  }, [backendUrl, fetchLogs, fetchEvaluations, calculateMetrics]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
      {/* Dashboard Title */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h2 style={{ margin: 0, fontSize: "1.5rem", fontWeight: 700 }}>AGENT OBSERVATORY</h2>
          <p style={{ margin: "4px 0 0 0", color: "var(--color-text-muted)", fontSize: "0.85rem" }}>
            Production-grade telemetry, traces, and LLM evaluation scoring
          </p>
        </div>
        <button onClick={() => { fetchLogs(); fetchEvaluations(); }} className="glow-btn-outline" style={{ padding: "6px 12px", borderRadius: "8px", fontSize: "0.8rem" }}>
          Refresh Data
        </button>
      </div>

      {/* Metrics Row */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: "16px" }}>
        {/* Metric 1 */}
        <div className="glass-panel" style={{ padding: "16px", display: "flex", flexDirection: "column" }}>
          <span style={{ fontSize: "0.8rem", color: "var(--color-text-muted)", fontWeight: 500 }}>TOTAL AGENT CALLS</span>
          <span style={{ fontSize: "1.8rem", fontWeight: 700, marginTop: "8px", color: "var(--accent-purple)" }}>
            {metrics.totalCalls}
          </span>
          <span style={{ fontSize: "0.7rem", color: "var(--accent-emerald)", marginTop: "4px" }}>
            ● Live telemetry connection active
          </span>
        </div>

        {/* Metric 2 */}
        <div className="glass-panel" style={{ padding: "16px", display: "flex", flexDirection: "column" }}>
          <span style={{ fontSize: "0.8rem", color: "var(--color-text-muted)", fontWeight: 500 }}>AVG LATENCY (MS)</span>
          <span style={{ fontSize: "1.8rem", fontWeight: 700, marginTop: "8px", color: "var(--accent-cyan)" }}>
            {metrics.avgLatency}ms
          </span>
          <span style={{ fontSize: "0.7rem", color: "var(--color-text-muted)", marginTop: "4px" }}>
            Includes model response execution
          </span>
        </div>

        {/* Metric 3 */}
        <div className="glass-panel" style={{ padding: "16px", display: "flex", flexDirection: "column" }}>
          <span style={{ fontSize: "0.8rem", color: "var(--color-text-muted)", fontWeight: 500 }}>EST. TOKENS CONSUMED</span>
          <span style={{ fontSize: "1.8rem", fontWeight: 700, marginTop: "8px", color: "var(--accent-purple)" }}>
            {metrics.totalTokens.toLocaleString()}
          </span>
          <span style={{ fontSize: "0.7rem", color: "var(--color-text-muted)", marginTop: "4px" }}>
            Model Harness logging enabled
          </span>
        </div>

        {/* Metric 4 */}
        <div className="glass-panel" style={{ padding: "16px", display: "flex", flexDirection: "column" }}>
          <span style={{ fontSize: "0.8rem", color: "var(--color-text-muted)", fontWeight: 500 }}>ERROR OR SECURITY REJECTIONS</span>
          <span style={{ fontSize: "1.8rem", fontWeight: 700, marginTop: "8px", color: metrics.errorCount > 0 ? "var(--accent-rose)" : "var(--accent-emerald)" }}>
            {metrics.errorCount}
          </span>
          <span style={{ fontSize: "0.7rem", color: "var(--color-text-muted)", marginTop: "4px" }}>
            Safety and guardrail violations
          </span>
        </div>
      </div>

      {/* Grid: Live Logs Console & Evaluation Logs */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px", minHeight: "350px" }}>
        
        {/* Left: Telemetry Logger Console */}
        <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", height: "450px" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid var(--border-subtle)", paddingBottom: "10px", marginBottom: "12px" }}>
            <span style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--color-text-muted)" }}>LIVE TELEMETRY STREAM</span>
            <span style={{
              background: "rgba(6, 182, 212, 0.1)",
              border: "1px solid rgba(6, 182, 212, 0.3)",
              color: "var(--accent-cyan)",
              fontSize: "0.7rem",
              padding: "2px 8px",
              borderRadius: "10px",
              fontWeight: 600
            }}>SSE LOGS</span>
          </div>

          <div style={{
            flex: 1,
            background: "rgba(5, 5, 8, 0.9)",
            border: "1px solid var(--border-subtle)",
            borderRadius: "8px",
            padding: "12px",
            fontFamily: "var(--font-mono)",
            fontSize: "0.75rem",
            color: "#34d399", // hacker green console style
            overflowY: "auto",
            display: "flex",
            flexDirection: "column",
            gap: "8px"
          }}>
            {logs.length === 0 ? (
              <span style={{ color: "var(--color-text-muted)" }}>Console idle. Awaiting agent interactions...</span>
            ) : (
              logs.map((log) => (
                <div key={log.id} style={{ borderBottom: "1px solid rgba(52, 211, 153, 0.1)", paddingBottom: "6px" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", color: "#a7f3d0" }}>
                    <span>[{log.timestamp.split("T")[1]?.slice(0, 8)}] <b>{log.agent_name}</b>: {log.action}</span>
                    <span style={{ color: "var(--color-text-muted)" }}>{log.latency_ms}ms</span>
                  </div>
                  {log.error_message ? (
                    <div style={{ color: "var(--accent-rose)", padding: "2px 0 0 8px" }}>
                      ERROR: {log.error_message}
                    </div>
                  ) : null}
                  {log.input_data && (
                    <div style={{ color: "var(--color-text-muted)", paddingLeft: "8px", wordBreak: "break-all" }}>
                      in: {JSON.stringify(log.input_data)}
                    </div>
                  )}
                  {log.output_data && (
                    <div style={{ color: "var(--color-text-muted)", paddingLeft: "8px", wordBreak: "break-all" }}>
                      out: {JSON.stringify(log.output_data)}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        {/* Right: Quality Evaluations Board */}
        <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", height: "450px" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid var(--border-subtle)", paddingBottom: "10px", marginBottom: "12px" }}>
            <span style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--color-text-muted)" }}>EVALUATION BOARD</span>
            <span style={{
              background: "rgba(16, 185, 129, 0.1)",
              border: "1px solid rgba(16, 185, 129, 0.3)",
              color: "var(--accent-emerald)",
              fontSize: "0.7rem",
              padding: "2px 8px",
              borderRadius: "10px",
              fontWeight: 600
            }}>QUALITY GRADES</span>
          </div>

          <div style={{
            flex: 1,
            overflowY: "auto",
            display: "flex",
            flexDirection: "column",
            gap: "12px"
          }}>
            {evalLogs.length === 0 ? (
              <div style={{ color: "var(--color-text-muted)", padding: "10px" }}>No evaluation grades recorded yet. Run a chat query to evaluate.</div>
            ) : (
              evalLogs.map((e) => (
                <div key={e.id} style={{
                  background: "rgba(255, 255, 255, 0.02)",
                  border: "1px solid var(--border-subtle)",
                  borderRadius: "8px",
                  padding: "10px 14px"
                }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem", fontWeight: 600, color: "var(--color-text-main)" }}>
                    <span>Agent: {e.agent_name} ({e.action})</span>
                    <span style={{ fontSize: "0.7rem", color: "var(--color-text-muted)" }}>
                      {e.timestamp?.split("T")[1]?.slice(0, 5)}
                    </span>
                  </div>
                  
                  {/* Scores progress bar style */}
                  <div style={{ display: "flex", gap: "16px", marginTop: "8px", fontSize: "0.75rem" }}>
                    <div style={{ flex: 1 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "4px" }}>
                        <span>Accuracy</span>
                        <span>{Math.round(e.accuracy * 100)}%</span>
                      </div>
                      <div style={{ height: "4px", background: "rgba(255, 255, 255, 0.05)", borderRadius: "2px", overflow: "hidden" }}>
                        <div style={{ height: "100%", width: `${e.accuracy * 100}%`, background: "var(--accent-cyan)" }} />
                      </div>
                    </div>

                    <div style={{ flex: 1 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "4px" }}>
                        <span>Hallucination</span>
                        <span>{Math.round(e.hallucination_rate * 100)}%</span>
                      </div>
                      <div style={{ height: "4px", background: "rgba(255, 255, 255, 0.05)", borderRadius: "2px", overflow: "hidden" }}>
                        <div style={{ height: "100%", width: `${e.hallucination_rate * 100}%`, background: e.hallucination_rate > 0.2 ? "var(--accent-rose)" : "var(--accent-emerald)" }} />
                      </div>
                    </div>
                  </div>

                  {e.notes && (
                    <div style={{ marginTop: "8px", fontSize: "0.75rem", color: "var(--color-text-muted)" }}>
                      <b>Notes</b>: {e.notes}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

      </div>
    </div>
  );
}
