import React, { useState } from "react";

export default function CodeWorkspace({ backendUrl }) {
  const [code, setCode] = useState("# Write your Python code here...\n\nprint('Hello VAHI OS!')\n");
  const [language, setLanguage] = useState("python");
  const [output, setOutput] = useState("");
  const [isRunning, setIsRunning] = useState(false);

  const handleRun = async () => {
    setIsRunning(true);
    setOutput("Running in secure sandbox...");
    
    try {
      const res = await fetch(`${backendUrl}/api/sandbox`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code, language }),
      });
      
      if (!res.ok) {
        throw new Error("Sandbox execution failed");
      }
      
      const data = await res.json();
      if (data.success) {
        setOutput(`> Execution Successful (Exit code 0)\n\n${data.stdout}`);
      } else {
        setOutput(`> Execution Failed (Exit code ${data.exit_code})\n\n${data.output || data.stderr}`);
      }
    } catch (err) {
      setOutput(`> Error: ${err.message}`);
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="glass-panel" style={{ display: "flex", flexDirection: "column", height: "100%", padding: "20px", gap: "16px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid var(--border-subtle)", paddingBottom: "12px" }}>
        <div>
          <h2 style={{ margin: 0, fontSize: "1.3rem", fontWeight: 700, color: "var(--accent-purple)" }}>CODE WORKSPACE</h2>
          <span style={{ fontSize: "0.8rem", color: "var(--color-text-muted)" }}>Secure Sandboxed Execution Environment</span>
        </div>
        
        <div style={{ display: "flex", gap: "12px" }}>
          <select 
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            style={{
              background: "rgba(15, 17, 26, 0.8)",
              border: "1px solid var(--border-subtle)",
              color: "var(--color-text-main)",
              padding: "6px 12px",
              borderRadius: "8px",
              outline: "none",
              cursor: "pointer"
            }}
          >
            <option value="python">Python 3</option>
            <option value="java">Java</option>
          </select>
          
          <button 
            onClick={handleRun}
            disabled={isRunning}
            className="glow-btn"
            style={{ padding: "6px 16px", borderRadius: "8px" }}
          >
            {isRunning ? "Running..." : "Run Code"}
          </button>
        </div>
      </div>
      
      <div style={{ display: "flex", flex: 1, gap: "16px" }}>
        {/* Editor Pane */}
        <div style={{ flex: 2, display: "flex", flexDirection: "column", gap: "8px" }}>
          <div style={{ fontSize: "0.8rem", fontWeight: 600, color: "var(--color-text-muted)" }}>EDITOR</div>
          <textarea
            value={code}
            onChange={(e) => setCode(e.target.value)}
            spellCheck="false"
            style={{
              flex: 1,
              background: "rgba(5, 5, 8, 0.6)",
              border: "1px solid var(--border-subtle)",
              borderRadius: "8px",
              padding: "16px",
              color: "#e2e8f0",
              fontFamily: "var(--font-mono)",
              fontSize: "0.9rem",
              lineHeight: "1.5",
              outline: "none",
              resize: "none"
            }}
          />
        </div>
        
        {/* Output Pane */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: "8px" }}>
          <div style={{ fontSize: "0.8rem", fontWeight: 600, color: "var(--color-text-muted)" }}>TERMINAL</div>
          <div style={{
            flex: 1,
            background: "rgba(5, 5, 8, 0.9)",
            border: "1px solid var(--border-subtle)",
            borderRadius: "8px",
            padding: "16px",
            color: "#34d399",
            fontFamily: "var(--font-mono)",
            fontSize: "0.85rem",
            whiteSpace: "pre-wrap",
            overflowY: "auto"
          }}>
            {output || "Output will appear here..."}
          </div>
        </div>
      </div>
    </div>
  );
}
