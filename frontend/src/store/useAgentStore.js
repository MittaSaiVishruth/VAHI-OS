import { create } from "zustand";

const normalizeAgentRecord = (agentName, event) => {
  const base = {
    name: agentName,
    lastAction: event.action || "unknown",
    lastSeen: event.timestamp,
    status: "idle",
    details: event.details || {},
    durationMs: event.details?.duration || 0,
    successRate: event.details?.success_rate || 0,
  };

  switch (event.event_type) {
    case "agent_started":
      return { ...base, status: "active", startedAt: event.timestamp };
    case "agent_completed":
      return {
        ...base,
        status: event.details?.status || "success",
        durationMs: event.details?.duration || base.durationMs,
        completedAt: event.timestamp,
      };
    case "security_event":
      return { ...base, status: "alert" };
    case "evaluation":
      return { ...base, status: "evaluated" };
    default:
      return base;
  }
};

const upsertAgent = (agents, agentName, event) => {
  const idx = agents.findIndex((a) => a.name === agentName);
  const updated = normalizeAgentRecord(agentName, event);
  if (idx >= 0) {
    return [
      ...agents.slice(0, idx),
      { ...agents[idx], ...updated },
      ...agents.slice(idx + 1),
    ];
  }
  return [updated, ...agents];
};

export const useAgentStore = create((set, get) => ({
  agents: [],
  traces: [],
  evaluations: [],
  securityEvents: [],
  mcpCalls: [],
  memoryEvents: [],
  executionTrace: [],
  events: [],
  eventStreamStatus: "disconnected",
  speechMetadata: null,

  appendTrace: (trace) => set((state) => ({ traces: [trace, ...state.traces] })),
  setSpeechMetadata: (metadata) => set({ speechMetadata: metadata }),
  setEventStreamStatus: (status) => set({ eventStreamStatus: status }),

  addEvent: (event) => {
    set((state) => {
      const next = { ...state };
      const typed = event.event_type || event.type || "unknown";
      next.events = [event, ...state.events].slice(0, 200);

      if (event.agent) {
        next.agents = upsertAgent(state.agents, event.agent, event);
      }

      if (typed === "evaluation") {
        next.evaluations = [event, ...state.evaluations].slice(0, 50);
      }
      if (typed === "security_event") {
        next.securityEvents = [event, ...state.securityEvents].slice(0, 50);
      }
      if (typed === "mcp_call") {
        next.mcpCalls = [event, ...state.mcpCalls].slice(0, 100);
      }
      if (typed === "memory_retrieval") {
        next.memoryEvents = [event, ...state.memoryEvents].slice(0, 100);
      }
      if (typed === "a2a_communication") {
        next.executionTrace = [event, ...state.executionTrace].slice(0, 100);
      }
      if (typed === "telemetry") {
        next.events = [event, ...next.events].slice(0, 200);
      }

      return next;
    });
  },

  initializeStream: (backendUrl) => {
    if (typeof window === "undefined") return;
    if (window.__VAHI_OS_SSE_INITIALIZED__) return;
    window.__VAHI_OS_SSE_INITIALIZED__ = true;

    const source = new EventSource(`${backendUrl}/api/stream`);
    get().setEventStreamStatus("connecting");

    source.onopen = () => {
      get().setEventStreamStatus("connected");
    };

    source.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        get().addEvent(payload);
      } catch (err) {
        console.error("AgentStore SSE parse error:", err);
      }
    };

    source.onerror = () => {
      get().setEventStreamStatus("error");
      source.close();
      setTimeout(() => {
        window.__VAHI_OS_SSE_INITIALIZED__ = false;
        get().initializeStream(backendUrl);
      }, 2000);
    };
  },
}));
