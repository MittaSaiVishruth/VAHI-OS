import { useState, useEffect } from "react";

export default function KnowledgeDashboard({ backendUrl = "http://localhost:8000" }) {
  const [documents, setDocuments] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState(null);
  const [selectedDoc, setSelectedDoc] = useState(null);

  const fetchDocuments = async () => {
    try {
      const res = await fetch(`${backendUrl}/api/mcp/call`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tool_name: "list_documents", arguments: {} })
      });
      if (res.ok) {
        const data = await res.json();
        if (data.success && data.documents) {
          setDocuments(data.documents);
        }
      }
    } catch (err) {
      console.error("Failed to load knowledge documents:", err);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  const handleUpload = async (file) => {
    if (!file) return;
    setIsUploading(true);
    setUploadStatus("Uploading document...");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${backendUrl}/api/knowledge/upload`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) throw new Error("Upload failed");
      const data = await response.json();
      setUploadStatus(`Success! Document ingested with ${data.chunk_count} chunks.`);
      fetchDocuments();
    } catch (err) {
      console.error("Knowledge upload error:", err);
      setUploadStatus("Failed to upload document.");
    } finally {
      setIsUploading(false);
      setTimeout(() => setUploadStatus(null), 5000);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files.length > 0) {
      handleUpload(e.dataTransfer.files[0]);
    }
  };

  const handleDelete = async (doc_id) => {
    try {
      await fetch(`${backendUrl}/api/mcp/call`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tool_name: "delete_document", arguments: { document_id: doc_id } })
      });
      fetchDocuments();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "18px", height: "100%" }}>
      <div>
        <h2 style={{ margin: 0, fontSize: "1.5rem", fontWeight: 700 }}>KNOWLEDGE PLATFORM</h2>
        <p style={{ margin: "4px 0 0 0", color: "var(--color-text-muted)", fontSize: "0.85rem" }}>
          Local knowledge base. Documents here can be searched and referenced by agents.
        </p>
      </div>

      <div 
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
        className="glass-panel"
        style={{
          padding: "24px",
          textAlign: "center",
          borderStyle: "dashed",
          borderColor: isUploading ? "var(--accent-purple)" : "var(--border-subtle)",
          background: isUploading ? "rgba(168, 85, 247, 0.05)" : "rgba(25, 27, 38, 0.2)",
          cursor: "pointer",
          borderRadius: "14px"
        }}
      >
        <input 
          type="file" 
          id="knowledge-file" 
          accept=".pdf,.txt,.md" 
          onChange={(e) => { if(e.target.files.length > 0) handleUpload(e.target.files[0]); }} 
          style={{ display: "none" }} 
        />
        <label htmlFor="knowledge-file" style={{ cursor: "pointer", display: "block" }}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--accent-cyan)" strokeWidth="2" style={{ marginBottom: "12px" }}>
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="17 8 12 3 7 8"></polyline>
            <line x1="12" y1="3" x2="12" y2="15"></line>
          </svg>
          <div style={{ fontSize: "1rem", fontWeight: 600 }}>
            {uploadStatus || "Drag and Drop PDF, TXT, or MD files to Ingest"}
          </div>
        </label>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "16px" }}>
        {documents.map((doc) => (
          <div key={doc.document_id} className="glass-panel" style={{ padding: "16px", display: "flex", flexDirection: "column", gap: "12px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
              <div style={{ fontWeight: 600, fontSize: "1.05rem" }}>{doc.source_name}</div>
              <button 
                onClick={() => handleDelete(doc.document_id)}
                style={{ background: "transparent", border: "none", color: "var(--accent-rose)", cursor: "pointer" }}
                title="Delete Document"
              >
                ✕
              </button>
            </div>
            <div style={{ fontSize: "0.8rem", color: "var(--color-text-muted)" }}>
              ID: {doc.document_id.substring(0,8)}... | Chunks: {doc.chunk_count}
            </div>
            <button className="glow-btn-outline" onClick={() => setSelectedDoc(doc)}>Preview</button>
          </div>
        ))}
        {documents.length === 0 && (
          <div style={{ color: "var(--color-text-muted)" }}>No documents indexed.</div>
        )}
      </div>

      {selectedDoc && (
        <div className="glass-panel" style={{ position: "fixed", top: "10%", left: "10%", right: "10%", bottom: "10%", zIndex: 100, padding: "24px", display: "flex", flexDirection: "column", background: "rgba(15, 17, 26, 0.95)", border: "1px solid var(--accent-cyan)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "16px" }}>
            <h3 style={{ margin: 0 }}>Preview: {selectedDoc.source_name}</h3>
            <button className="glow-btn" onClick={() => setSelectedDoc(null)}>Close</button>
          </div>
          <div style={{ flex: 1, overflowY: "auto", color: "var(--color-text-muted)", fontSize: "0.9rem", whiteSpace: "pre-wrap" }}>
            This is a preview of the document. For security reasons, full text is managed by the MCP server and is chunked. <br/><br/>
            Metadata: <br/>
            - ID: {selectedDoc.document_id} <br/>
            - Chunks: {selectedDoc.chunk_count} <br/>
            <br/>
            Use the Chat interface to ask questions about this document (the agent will use the Local Knowledge MCP to retrieve relevant chunks).
          </div>
        </div>
      )}
    </div>
  );
}
