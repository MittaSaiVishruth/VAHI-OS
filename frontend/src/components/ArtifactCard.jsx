import React from "react";

export default function ArtifactCard({ artifact, onOpen, onDownload, onCopy, onRegenerate }) {
  return (
    <div className="glass-panel" style={{ padding: "12px", borderRadius: "12px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <div>
          <div style={{ fontSize: "0.95rem", fontWeight: 700 }}>{artifact.title}</div>
          <div style={{ fontSize: "0.8rem", color: "var(--color-text-muted)", marginTop: "6px" }}>{artifact.type} • {artifact.generated_by_agent}</div>
          <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)", marginTop: "6px" }}>{new Date(artifact.timestamp).toLocaleString()}</div>
        </div>
        <div style={{ display: "flex", gap: "8px" }}>
          <button className="glow-btn-outline" onClick={() => onOpen(artifact)} style={{ padding: "6px 10px" }}>Open</button>
          <button className="glow-btn-outline" onClick={() => onDownload(artifact)} style={{ padding: "6px 10px" }}>Download</button>
        </div>
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: "10px" }}>
        <div style={{ fontSize: "0.8rem", color: "var(--color-text-muted)" }}>Score: {artifact.evaluation_score ?? "-"}</div>
        <div style={{ display: "flex", gap: "8px" }}>
          <button className="glow-btn-outline" onClick={() => onCopy(artifact)} style={{ padding: "6px 10px" }}>Copy</button>
          <button className="glow-btn-outline" onClick={() => onRegenerate(artifact)} style={{ padding: "6px 10px" }}>Regenerate</button>
        </div>
      </div>
    </div>
  );
}
