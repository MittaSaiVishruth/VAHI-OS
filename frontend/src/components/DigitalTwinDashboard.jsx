import { useState, useEffect } from "react";

export default function DigitalTwinDashboard({ backendUrl = "http://localhost:8000" }) {
  const [profile, setProfile] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [artifacts, setArtifacts] = useState([]);
  const [streak, setStreak] = useState(0);
  const [deadlines, setDeadlines] = useState([]);
  const [continueSuggestion, setContinueSuggestion] = useState(null);
  const [weakTopics, setWeakTopics] = useState([]);

  useEffect(() => {
    const fetchTwinData = async () => {
      try {
        const [profileRes, tasksRes, artifactsRes, streakRes, deadlinesRes, continueRes, weakTopicsRes] = await Promise.all([
          fetch(`${backendUrl}/api/profile`),
          fetch(`${backendUrl}/api/tasks`),
          fetch(`${backendUrl}/api/artifacts?limit=10`),
          fetch(`${backendUrl}/api/twin/streak`),
          fetch(`${backendUrl}/api/twin/deadlines`),
          fetch(`${backendUrl}/api/twin/continue`),
          fetch(`${backendUrl}/api/twin/weak_topics`)
        ]);

        if (profileRes.ok) setProfile(await profileRes.json());
        if (tasksRes.ok) setTasks(await tasksRes.json());
        if (artifactsRes.ok) setArtifacts(await artifactsRes.json());
        if (streakRes.ok) { const d = await streakRes.json(); setStreak(d.streak || 0); }
        if (deadlinesRes.ok) setDeadlines(await deadlinesRes.json());
        if (continueRes.ok) { const d = await continueRes.json(); if (d.session_id) setContinueSuggestion(d); }
        if (weakTopicsRes.ok) setWeakTopics(await weakTopicsRes.json());
      } catch (err) {
        console.error("Failed to load Digital Twin data:", err);
      }
    };
    fetchTwinData();
  }, [backendUrl]);

  if (!profile) {
    return (
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", height: "100%" }}>
        <div style={{ color: "var(--color-text-muted)" }}>Loading Digital Twin...</div>
      </div>
    );
  }

  const activeTasks = tasks.filter(t => !t.completed);
  const completedTasks = tasks.filter(t => t.completed);
  
  // Safely parse JSON string arrays from profile if they came back as strings
  const parseList = (data) => {
    if (!data) return [];
    if (Array.isArray(data)) return data;
    try { return JSON.parse(data); } catch { return []; }
  };

  const skills = parseList(profile.skills);
  const courses = parseList(profile.courses);
  const interests = parseList(profile.interests);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "24px" }}>
      <div>
        <h2 style={{ margin: 0, fontSize: "1.5rem", fontWeight: 700 }}>STUDENT DIGITAL TWIN</h2>
        <p style={{ margin: "4px 0 0 0", color: "var(--color-text-muted)", fontSize: "0.85rem" }}>
          Live representation of user context, goals, and learning history used by the memory agent.
        </p>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px" }}>
        {/* Identity & Identity Panel */}
        <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "16px" }}>
          <h3 style={{ margin: 0, color: "var(--accent-cyan)", fontSize: "1rem", display: "flex", alignItems: "center", gap: "8px" }}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
              <circle cx="12" cy="7" r="4"></circle>
            </svg>
            Core Identity
          </h3>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
            <div>
              <div style={{ fontSize: "0.8rem", color: "var(--color-text-muted)" }}>Name</div>
              <div style={{ fontWeight: 600 }}>{profile.name || "N/A"}</div>
            </div>
            <div>
              <div style={{ fontSize: "0.8rem", color: "var(--color-text-muted)" }}>Major</div>
              <div style={{ fontWeight: 600 }}>{profile.major || "N/A"}</div>
            </div>
            <div>
              <div style={{ fontSize: "0.8rem", color: "var(--color-text-muted)" }}>Learning Style</div>
              <div style={{ fontWeight: 600 }}>{profile.learning_style || "N/A"}</div>
            </div>
            <div>
              <div style={{ fontSize: "0.8rem", color: "var(--color-text-muted)" }}>Memory Sync</div>
              <div style={{ fontWeight: 600, color: "var(--accent-emerald)" }}>Active</div>
            </div>
          </div>
        </div>

        {/* Productivity Panel */}
        <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "16px" }}>
          <h3 style={{ margin: 0, color: "var(--accent-purple)", fontSize: "1rem", display: "flex", alignItems: "center", gap: "8px" }}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
            </svg>
            Productivity Pulse
          </h3>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: "12px" }}>
            <div style={{ background: "rgba(168, 85, 247, 0.1)", padding: "12px", borderRadius: "8px" }}>
              <div style={{ fontSize: "1.5rem", fontWeight: 700, color: "var(--accent-purple)" }}>{activeTasks.length}</div>
              <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)" }}>Active Projects</div>
            </div>
            <div style={{ background: "rgba(16, 185, 129, 0.1)", padding: "12px", borderRadius: "8px" }}>
              <div style={{ fontSize: "1.5rem", fontWeight: 700, color: "var(--accent-emerald)" }}>{completedTasks.length}</div>
              <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)" }}>Tasks Completed</div>
            </div>
            <div style={{ background: "rgba(245, 158, 11, 0.1)", padding: "12px", borderRadius: "8px" }}>
              <div style={{ fontSize: "1.5rem", fontWeight: 700, color: "var(--accent-orange)" }}>{artifacts.length}</div>
              <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)" }}>Artifacts Built</div>
            </div>
            <div style={{ background: "rgba(6, 182, 212, 0.1)", padding: "12px", borderRadius: "8px" }}>
              <div style={{ fontSize: "1.5rem", fontWeight: 700, color: "var(--accent-cyan)" }}>🔥 {streak}</div>
              <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)" }}>Day Streak</div>
            </div>
          </div>
        </div>
      </div>

      {/* Continue Previous Work Suggestion */}
      {continueSuggestion && (
        <div className="glass-panel" style={{ padding: "16px", display: "flex", alignItems: "center", gap: "16px", border: "1px solid rgba(168, 85, 247, 0.3)", background: "rgba(168, 85, 247, 0.05)" }}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="var(--accent-purple)" strokeWidth="2">
            <polyline points="13 17 18 12 13 7"></polyline><polyline points="6 17 11 12 6 7"></polyline>
          </svg>
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: "0.9rem", fontWeight: 600 }}>Continue where you left off?</div>
            <div style={{ fontSize: "0.8rem", color: "var(--color-text-muted)", marginTop: "4px" }}>
              "{continueSuggestion.last_message?.substring(0, 80)}{continueSuggestion.last_message?.length > 80 ? "..." : ""}"
            </div>
          </div>
          <span style={{ fontSize: "0.75rem", color: "var(--color-text-muted)" }}>{continueSuggestion.timestamp}</span>
        </div>
      )}

      {/* Upcoming Deadlines */}
      {deadlines.length > 0 && (
        <div className="glass-panel" style={{ padding: "20px" }}>
          <h3 style={{ margin: "0 0 16px 0", color: "var(--accent-rose)", fontSize: "1rem", display: "flex", alignItems: "center", gap: "8px" }}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline>
            </svg>
            Upcoming Deadlines
          </h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
            {deadlines.map((task, idx) => (
              <div key={idx} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "10px 14px", background: "rgba(255,255,255,0.03)", borderRadius: "10px", border: "1px solid var(--border-subtle)" }}>
                <div>
                  <div style={{ fontSize: "0.9rem", fontWeight: 600 }}>{task.title}</div>
                  <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)" }}>{task.subject} • Priority: {task.priority}</div>
                </div>
                <span style={{ fontSize: "0.8rem", color: "var(--accent-rose)", fontWeight: 600 }}>{task.due_date}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px" }}>
        {/* Skills & Knowledge Graph */}
        <div className="glass-panel" style={{ padding: "20px" }}>
          <h3 style={{ margin: "0 0 16px 0", color: "var(--color-text-main)", fontSize: "1rem" }}>Knowledge Graph</h3>
          
          <div style={{ marginBottom: "16px" }}>
            <div style={{ fontSize: "0.85rem", color: "var(--color-text-muted)", marginBottom: "8px" }}>Strongest Skills</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
              {skills.map((skill, idx) => (
                <span key={idx} style={{ background: "rgba(168, 85, 247, 0.15)", color: "#e9d5ff", padding: "4px 10px", borderRadius: "6px", fontSize: "0.8rem" }}>
                  {skill}
                </span>
              ))}
            </div>
          </div>

          <div style={{ marginBottom: "16px" }}>
            <div style={{ fontSize: "0.85rem", color: "var(--color-text-muted)", marginBottom: "8px" }}>Current Courses</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
              {courses.map((course, idx) => (
                <span key={idx} style={{ border: "1px solid var(--border-subtle)", padding: "4px 10px", borderRadius: "6px", fontSize: "0.8rem", color: "var(--color-text-muted)" }}>
                  {course}
                </span>
              ))}
            </div>
          </div>

          <div style={{ marginBottom: "16px" }}>
            <div style={{ fontSize: "0.85rem", color: "var(--color-text-muted)", marginBottom: "8px" }}>Weak Topics (Needs Focus)</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
              {weakTopics.map((topic, idx) => (
                <span key={idx} style={{ background: "rgba(244, 63, 94, 0.1)", color: "var(--accent-rose)", padding: "4px 10px", borderRadius: "6px", fontSize: "0.8rem", border: "1px solid rgba(244, 63, 94, 0.2)" }}>
                  {topic}
                </span>
              ))}
            </div>
          </div>

          <div>
            <div style={{ fontSize: "0.85rem", color: "var(--color-text-muted)", marginBottom: "8px" }}>Interests</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
              {interests.map((interest, idx) => (
                <span key={idx} style={{ background: "rgba(16, 185, 129, 0.1)", color: "var(--accent-emerald)", padding: "4px 10px", borderRadius: "6px", fontSize: "0.8rem" }}>
                  {interest}
                </span>
              ))}
            </div>
          </div>
        </div>

        {/* Recent Memories & Timeline */}
        <div className="glass-panel" style={{ padding: "20px" }}>
          <h3 style={{ margin: "0 0 16px 0", color: "var(--color-text-main)", fontSize: "1rem" }}>Memory Highlights</h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
            {artifacts.slice(0, 4).map((art, idx) => (
              <div key={idx} style={{ display: "flex", alignItems: "flex-start", gap: "12px", borderBottom: "1px solid var(--border-subtle)", paddingBottom: "12px" }}>
                <div style={{ width: "8px", height: "8px", background: "var(--accent-cyan)", borderRadius: "50%", marginTop: "6px" }} />
                <div>
                  <div style={{ fontSize: "0.9rem", fontWeight: 500 }}>Generated Artifact: {art.title}</div>
                  <div style={{ fontSize: "0.75rem", color: "var(--color-text-muted)" }}>Type: {art.type} • Source: {art.generated_by_agent}</div>
                </div>
              </div>
            ))}
            {artifacts.length === 0 && (
              <div style={{ fontSize: "0.85rem", color: "var(--color-text-muted)" }}>No recent artifacts. Let the agents build something!</div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
