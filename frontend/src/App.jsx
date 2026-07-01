import { useState, useEffect } from "react";
import { useAgentStore } from "./store/useAgentStore";
import ChatInterface from "./components/ChatInterface";
import RelaxMode from "./components/RelaxMode";
import ObservatoryDashboard from "./components/ObservatoryDashboard";
import ArtifactsDashboard from "./components/ArtifactsDashboard";
import AgentFlowVisualizer from "./components/AgentFlowVisualizer";
import CodeWorkspace from "./components/CodeWorkspace";
import DigitalTwinDashboard from "./components/DigitalTwinDashboard";
import KnowledgeDashboard from "./components/KnowledgeDashboard";

const BACKEND_URL = "http://localhost:8000";

export default function App() {
  const [activeTab, setActiveTab] = useState("chat"); // 'chat' | 'observatory' | 'relax'
  const [activeSessionId] = useState(() => "vahi_session_" + Math.random().toString(36).substring(2, 9));
  const [lastTrace, setLastTrace] = useState(null);
  const [playlistInfo, setPlaylistInfo] = useState(null);
  const initializeStream = useAgentStore((state) => state.initializeStream);

  useEffect(() => {
    initializeStream(BACKEND_URL);
  }, [initializeStream]);

  // Student profile state
  const [profile, setProfile] = useState({
    name: "VR",
    major: "Computer Science",
    skills: ["Python", "Java"],
    courses: ["Algorithms", "Software Engineering"]
  });

  const fetchProfile = async () => {
    try {
      const res = await fetch(`${BACKEND_URL}/api/profile`);
      if (res.ok) {
        const data = await res.json();
        setProfile(data);
      }
    } catch (err) {
      console.error("Fetch profile error:", err);
    }
  };

  // Initialize session and fetch student profile
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    fetchProfile();
  }, []);

  const handleNewChatResponse = (responseData) => {
    // Save execution trace
    if (responseData.trace) {
      setLastTrace(responseData.trace);
    }

    // Auto-switch to Relax Mode tab if relax intent is matched
    if (responseData.intent === "relax" && responseData.agent_response_data) {
      setPlaylistInfo(responseData.agent_response_data);
      setActiveTab("relax");
    }

    // Refresh profile in case resume analyzer edited skills/major
    if (responseData.intent === "general" || responseData.agent_response_data?.name) {
      fetchProfile();
    }
  };

  return (
    <div className="app-container">
      {/* Sidebar Navigation */}
      <div className="sidebar">
        {/* Logo */}
        <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "24px" }}>
          <div style={{
            width: "10px",
            height: "10px",
            background: "var(--accent-purple)",
            borderRadius: "50%",
            boxShadow: "0 0 10px var(--accent-purple)"
          }} />
          <h1 style={{
            fontSize: "1.3rem",
            fontWeight: 700,
            margin: 0,
            background: "linear-gradient(to right, #ffffff, #94a3b8)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent"
          }}>VAHI OS</h1>
        </div>

        {/* Navigation Items */}
        <div style={{ display: "flex", flexDirection: "column", gap: "8px", flex: 1 }}>
          <button
            onClick={() => setActiveTab("chat")}
            className={activeTab === "chat" ? "glow-btn" : "glow-btn-outline"}
            style={{ width: "100%", justifyContent: "flex-start", padding: "12px 16px" }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
            </svg>
            <span>Main Chat</span>
          </button>

          <button
            onClick={() => setActiveTab("twin")}
            className={activeTab === "twin" ? "glow-btn" : "glow-btn-outline"}
            style={{ width: "100%", justifyContent: "flex-start", padding: "12px 16px" }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
              <circle cx="8.5" cy="7" r="4" />
              <line x1="20" y1="8" x2="20" y2="14" />
              <line x1="23" y1="11" x2="17" y2="11" />
            </svg>
            <span>Digital Twin</span>
          </button>

          <button
            onClick={() => setActiveTab("observatory")}
            className={activeTab === "observatory" ? "glow-btn" : "glow-btn-outline"}
            style={{ width: "100%", justifyContent: "flex-start", padding: "12px 16px" }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
              <line x1="9" y1="3" x2="9" y2="21" />
              <line x1="15" y1="3" x2="15" y2="21" />
              <line x1="3" y1="9" x2="21" y2="9" />
              <line x1="3" y1="15" x2="21" y2="15" />
            </svg>
            <span>Observatory</span>
          </button>

          <button
            onClick={() => setActiveTab("knowledge")}
            className={activeTab === "knowledge" ? "glow-btn" : "glow-btn-outline"}
            style={{ width: "100%", justifyContent: "flex-start", padding: "12px 16px" }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
              <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
            </svg>
            <span>Knowledge</span>
          </button>

          <button
            onClick={() => setActiveTab("artifacts")}
            className={activeTab === "artifacts" ? "glow-btn" : "glow-btn-outline"}
            style={{ width: "100%", justifyContent: "flex-start", padding: "12px 16px" }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 2v6" />
              <path d="M5 8v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8" />
              <path d="M9 12h6" />
            </svg>
            <span>Artifacts</span>
          </button>

          <button
            onClick={() => setActiveTab("code")}
            className={activeTab === "code" ? "glow-btn" : "glow-btn-outline"}
            style={{ width: "100%", justifyContent: "flex-start", padding: "12px 16px" }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="16 18 22 12 16 6" />
              <polyline points="8 6 2 12 8 18" />
            </svg>
            <span>Code Workspace</span>
          </button>

          <button
            onClick={() => setActiveTab("relax")}
            className={activeTab === "relax" ? "glow-btn" : "glow-btn-outline"}
            style={{ width: "100%", justifyContent: "flex-start", padding: "12px 16px" }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M9 18V5l12-2v13" />
              <circle cx="6" cy="18" r="3" />
              <circle cx="18" cy="16" r="3" />
            </svg>
            <span>Relax Mode</span>
          </button>
        </div>

        {/* Profile Card Memory Widget */}
        <div className="glass-panel" style={{ padding: "14px", marginTop: "auto", fontSize: "0.85rem" }}>
          <div style={{ color: "var(--accent-purple)", fontWeight: 700, borderBottom: "1px solid var(--border-subtle)", paddingBottom: "6px", marginBottom: "8px" }}>
            PROFILE MEMORY
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
            <div>
              <span style={{ color: "var(--color-text-muted)" }}>Name: </span>
              <span style={{ fontWeight: 600 }}>{profile.name}</span>
            </div>
            <div>
              <span style={{ color: "var(--color-text-muted)" }}>Major: </span>
              <span style={{ fontWeight: 600 }}>{profile.major}</span>
            </div>
            <div>
              <div style={{ color: "var(--color-text-muted)", marginBottom: "2px" }}>Skills:</div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "4px" }}>
                {(profile.skills || []).slice(0, 3).map((s, i) => (
                  <span key={i} style={{ background: "rgba(168, 85, 247, 0.15)", color: "#e9d5ff", padding: "1px 6px", borderRadius: "4px", fontSize: "0.7rem" }}>
                    {s}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Panel Viewport */}
      <div className="main-content">
        {activeTab === "chat" && (
          <div style={{ display: "flex", flexDirection: "column", gap: "24px", height: "100%" }}>
            <div style={{ flex: 1 }}>
              <ChatInterface
                activeSessionId={activeSessionId}
                onNewResponse={handleNewChatResponse}
                onProfileUpdated={fetchProfile}
                backendUrl={BACKEND_URL}
              />
            </div>
            <div style={{ height: "180px", minHeight: "180px" }}>
              <AgentFlowVisualizer trace={lastTrace} />
            </div>
          </div>
        )}

        {activeTab === "twin" && (
          <DigitalTwinDashboard backendUrl={BACKEND_URL} />
        )}

        {activeTab === "observatory" && (
          <ObservatoryDashboard />
        )}

        {activeTab === "knowledge" && (
          <KnowledgeDashboard backendUrl={BACKEND_URL} />
        )}

        {activeTab === "artifacts" && (
          <ArtifactsDashboard />
        )}

        {activeTab === "code" && (
          <CodeWorkspace backendUrl={BACKEND_URL} />
        )}

        {activeTab === "relax" && (
          <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "80%" }}>
            <div style={{ width: "100%", maxWidth: "550px" }}>
              <RelaxMode
                onClose={() => setActiveTab("chat")}
                playlistInfo={playlistInfo}
              />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
