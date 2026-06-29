import { useState, useEffect, useRef } from "react";

export default function ChatInterface({ activeSessionId, onNewResponse, onProfileUpdated, backendUrl }) {
  const [messages, setMessages] = useState([
    {
      sender: "system",
      text: "Welcome to VAHI OS, your AI Chief of Staff. I can coordinate study schedules, assist with coding assignments, search for research resources, or switch to Relax Mode. How can I help you today?",
      timestamp: new Date().toLocaleTimeString(),
    },
  ]);
  const [input, setInput] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState(null);
  const [alertInfo, setAlertInfo] = useState(null);
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const res = await fetch(`${backendUrl}/api/chat/history`);
        if (res.ok) {
          const history = await res.json();
          if (history && history.length > 0) {
            setMessages(history);
          }
        }
      } catch (err) {
        console.error("Failed to load chat history:", err);
      }
    };
    fetchHistory();
  }, [backendUrl]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  // Web Speech API Initialization
  const handleVoiceToggle = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Web Speech API is not supported in this browser. Please try Chrome, Edge, or Safari.");
      return;
    }

    if (isRecording) {
      setIsRecording(false);
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.lang = "en-US";
    recognition.interimResults = false;

    recognition.onstart = () => {
      setIsRecording(true);
    };

    recognition.onresult = (event) => {
      const text = event.results[0][0].transcript;
      setInput(text);
      setIsRecording(false);
    };

    recognition.onerror = (event) => {
      console.error("Speech recognition error", event);
      setIsRecording(false);
    };

    recognition.onend = () => {
      setIsRecording(false);
    };

    recognition.start();
  };

  const handleSend = async (e) => {
    if (e) e.preventDefault();
    if (!input.trim()) return;

    const userText = input;
    setInput("");
    
    // Add user message to log
    setMessages((prev) => [
      ...prev,
      { sender: "user", text: userText, timestamp: new Date().toLocaleTimeString() },
    ]);
    setIsTyping(true);

    try {
      const response = await fetch(`${backendUrl}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: userText,
          session_id: activeSessionId,
        }),
      });
      
      const data = await response.json();
      
      if (data.security_status === "blocked") {
        setAlertInfo("Security Threat Neutralized: A prompt injection attempt was detected and filtered.");
        setTimeout(() => setAlertInfo(null), 5000);
      }

      setMessages((prev) => [
        ...prev,
        { 
          sender: "vahi", 
          text: data.answer, 
          timestamp: new Date().toLocaleTimeString(),
          intent: data.intent,
          eval_metrics: data.evaluation,
          trace: data.trace,
          latency_ms: data.latency_ms,
          agent_data: data.agent_response_data
        },
      ]);
      
      if (onNewResponse) {
        onNewResponse(data);
      }
    } catch (err) {
      console.error("Chat error:", err);
      setMessages((prev) => [
        ...prev,
        { sender: "vahi", text: "Error: Could not connect to backend server. Make sure the FastAPI service is running.", timestamp: new Date().toLocaleTimeString() },
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  // Resume Drag & Drop Upload
  const handleResumeUpload = async (file) => {
    if (!file) return;
    setIsUploading(true);
    setUploadStatus("Uploading & parsing resume...");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${backendUrl}/api/resume`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Upload failed");
      }

      const data = await response.json();
      setUploadStatus(`Success! Hello ${data.name}. Loaded major: ${data.major}. Skills: ${data.skills.join(", ")}`);
      
      // Notify chat log
      setMessages((prev) => [
        ...prev,
        { 
          sender: "system", 
          text: `Resume Uploaded successfully. User Profile updated: Name is ${data.name}, major is ${data.major}. Academic settings stored in Long-Term Memory database.`, 
          timestamp: new Date().toLocaleTimeString() 
        },
      ]);
      
      if (onProfileUpdated) {
        onProfileUpdated();
      }
    } catch (err) {
      console.error("Resume upload error:", err);
      setUploadStatus("Failed to parse resume PDF. Ensure the file is not corrupted.");
    } finally {
      setIsUploading(false);
      setTimeout(() => setUploadStatus(null), 8000);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleResumeUpload(files[0]);
    }
  };

  const handleFileChange = (e) => {
    const files = e.target.files;
    if (files.length > 0) {
      handleResumeUpload(files[0]);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100%", gap: "16px" }}>
      {/* Alarm Alert for Security Filters */}
      {alertInfo && (
        <div style={{
          background: "rgba(244, 63, 94, 0.15)",
          border: "1px solid var(--accent-rose)",
          color: "#fda4af",
          padding: "12px 16px",
          borderRadius: "12px",
          display: "flex",
          alignItems: "center",
          gap: "12px",
          animation: "pulseGlow 1.5s infinite"
        }}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
            <line x1="12" y1="9" x2="12" y2="13"/>
            <line x1="12" y1="17" x2="12.01" y2="17"/>
          </svg>
          <span style={{ fontWeight: 500 }}>{alertInfo}</span>
        </div>
      )}

      {/* Messages Window */}
      <div className="glass-panel" style={{
        flex: 1,
        padding: "20px",
        overflowY: "auto",
        display: "flex",
        flexDirection: "column",
        gap: "16px",
        height: "50vh"
      }}>
        {messages.map((m, idx) => (
          <div key={idx} style={{
            alignSelf: m.sender === "user" ? "flex-end" : "flex-start",
            maxWidth: "75%",
            display: "flex",
            flexDirection: "column",
            gap: "4px"
          }}>
            {/* Sender Tag */}
            <div style={{
              fontSize: "0.8rem",
              color: "var(--color-text-muted)",
              alignSelf: m.sender === "user" ? "flex-end" : "flex-start",
              display: "flex",
              gap: "6px"
            }}>
              <span>{m.sender.toUpperCase()}</span>
              <span>•</span>
              <span>{m.timestamp}</span>
              {m.intent && <span style={{ color: "var(--accent-cyan)", fontWeight: 500 }}>({m.intent})</span>}
            </div>

            {/* Bubble */}
            <div style={{
              background: m.sender === "user" 
                ? "linear-gradient(135deg, rgba(168, 85, 247, 0.25) 0%, rgba(99, 102, 241, 0.25) 100%)" 
                : m.sender === "system"
                ? "rgba(16, 185, 129, 0.08)"
                : "rgba(255, 255, 255, 0.03)",
              border: m.sender === "user"
                ? "1px solid rgba(168, 85, 247, 0.4)"
                : m.sender === "system"
                ? "1px solid rgba(16, 185, 129, 0.3)"
                : "1px solid var(--border-subtle)",
              padding: "12px 16px",
              borderRadius: m.sender === "user" ? "16px 16px 4px 16px" : "16px 16px 16px 4px",
              whiteSpace: "pre-line",
              fontSize: "0.95rem",
              lineHeight: "1.5"
            }} className="markdown-content">
              {m.text}

              {/* Evaluation score chips inside responses */}
              {m.eval_metrics && (
                <div style={{
                  display: "flex",
                  gap: "8px",
                  marginTop: "12px",
                  paddingTop: "8px",
                  borderTop: "1px solid rgba(255, 255, 255, 0.05)",
                  fontSize: "0.75rem"
                }}>
                  <span style={{ color: "var(--accent-cyan)" }}>
                    Accuracy: <b>{(m.eval_metrics.accuracy * 100).toFixed(0)}%</b>
                  </span>
                  <span style={{ color: "var(--color-text-muted)" }}>|</span>
                  <span style={{ color: m.eval_metrics.hallucination_rate > 0.1 ? "var(--accent-rose)" : "var(--accent-emerald)" }}>
                    Hallucination: <b>{(m.eval_metrics.hallucination_rate * 100).toFixed(0)}%</b>
                  </span>
                  <span style={{ color: "var(--color-text-muted)" }}>|</span>
                  <span style={{ color: "var(--accent-emerald)" }}>
                    Tool Use: <b>{(m.eval_metrics.tool_success_rate * 100).toFixed(0)}%</b>
                  </span>
                </div>
              )}

              {/* Explainability Trace (Priority 3) */}
              {(m.trace || m.latency_ms || m.agent_data) && (
                <details style={{ marginTop: "12px", borderTop: "1px solid rgba(255, 255, 255, 0.05)", paddingTop: "8px", fontSize: "0.8rem", color: "var(--color-text-muted)" }}>
                  <summary style={{ cursor: "pointer", fontWeight: 500, color: "var(--accent-purple)", outline: "none" }}>
                    View Reasoning Trace {m.latency_ms ? `(${m.latency_ms}ms)` : ""}
                  </summary>
                  <div style={{ marginTop: "8px", display: "flex", flexDirection: "column", gap: "6px", background: "rgba(0,0,0,0.2)", padding: "10px", borderRadius: "8px" }}>
                    {m.trace && m.trace.map((t, i) => (
                      <div key={i} style={{ display: "flex", alignItems: "center", gap: "6px" }}>
                        <span style={{ color: "var(--accent-cyan)" }}>{t.sender}</span>
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg>
                        <span style={{ color: "var(--accent-emerald)" }}>{t.receiver}</span>
                        <span style={{ fontSize: "0.7rem", border: "1px solid var(--border-subtle)", padding: "2px 4px", borderRadius: "4px" }}>{t.action}</span>
                      </div>
                    ))}
                    {m.agent_data && m.agent_data.tools_used && (
                      <div style={{ marginTop: "4px" }}>
                        <span style={{ color: "var(--accent-orange)" }}>Tools executed: </span>
                        {m.agent_data.tools_used.join(", ")}
                      </div>
                    )}
                  </div>
                </details>
              )}
            </div>
          </div>
        ))}
        {isTyping && (
          <div style={{
            alignSelf: "flex-start",
            padding: "12px 16px",
            color: "var(--accent-cyan)",
            fontSize: "0.9rem",
            fontStyle: "italic",
            animation: "pulseGlow 1.5s infinite"
          }}>
            VAHI is processing your request...
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Inputs Bar */}
      <form onSubmit={handleSend} style={{ display: "flex", gap: "12px" }}>
        {/* Voice Trigger Button */}
        <button 
          type="button"
          onClick={handleVoiceToggle}
          className="glow-btn-outline" 
          style={{ 
            padding: "12px", 
            borderRadius: "14px",
            borderColor: isRecording ? "var(--accent-rose)" : "var(--border-subtle)",
            background: isRecording ? "rgba(244, 63, 94, 0.1)" : "transparent"
          }}
          title="Toggle Voice Input (Web Speech API)"
        >
          {isRecording ? (
            <svg width="20" height="20" viewBox="0 0 24 24" fill="var(--accent-rose)" stroke="var(--accent-rose)" strokeWidth="2">
              <rect x="6" y="4" width="4" height="16" rx="1"/>
              <rect x="14" y="4" width="4" height="16" rx="1"/>
            </svg>
          ) : (
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>
              <path d="M19 10v2a7 7 0 0 1-14 0v-2"/>
              <line x1="12" y1="19" x2="12" y2="22"/>
            </svg>
          )}
        </button>

        {/* Input box */}
        <input 
          type="text" 
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={isRecording ? "Listening..." : "Type study requests, coding assignments, or 'relax'..."}
          style={{
            flex: 1,
            background: "rgba(15, 17, 26, 0.8)",
            border: "1px solid var(--border-subtle)",
            borderRadius: "14px",
            padding: "0 16px",
            color: "var(--color-text-main)",
            outline: "none",
            fontSize: "0.95rem"
          }}
        />

        {/* Send Button */}
        <button type="submit" className="glow-btn" style={{ borderRadius: "14px" }}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
            <line x1="22" y1="2" x2="11" y2="13"/>
            <polygon points="22 2 15 22 11 13 2 9 22 2"/>
          </svg>
          <span>Send</span>
        </button>
      </form>

      {/* Drag and Drop Resume Upload Container */}
      <div 
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
        className="glass-panel"
        style={{
          padding: "16px",
          textAlign: "center",
          borderStyle: "dashed",
          borderColor: isUploading ? "var(--accent-purple)" : "var(--border-subtle)",
          background: isUploading ? "rgba(168, 85, 247, 0.05)" : "rgba(25, 27, 38, 0.2)",
          cursor: "pointer"
        }}
      >
        <input 
          type="file" 
          id="resume-file" 
          accept=".pdf" 
          onChange={handleFileChange} 
          style={{ display: "none" }} 
        />
        <label htmlFor="resume-file" style={{ cursor: "pointer", display: "block" }}>
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="var(--accent-purple)" strokeWidth="2" style={{ marginBottom: "8px" }}>
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="12" y1="18" x2="12" y2="12"/>
            <polyline points="9 15 12 12 15 15"/>
          </svg>
          <div style={{ fontSize: "0.9rem", fontWeight: 500 }}>
            {uploadStatus || "Drag and Drop your PDF Resume here, or click to upload"}
          </div>
          <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)", marginTop: "4px" }}>
            Extracts academic skills and updates long-term memory dynamically
          </div>
        </label>
      </div>
    </div>
  );
}
