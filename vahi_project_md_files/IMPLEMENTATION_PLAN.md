# VAHI OS – Master Implementation Plan

> This document tracks the full roadmap defined in [UPDATE.md](./UPDATE.md) across all 15 priorities.
> Status key: ✅ Done | 🔨 In Progress | ⬜ Not Started

---

## Sprint 0 — Stability (Priority 0) ✅

| Task | Status |
|------|--------|
| Fix frontend/backend communication issues | ✅ |
| Add loading indicators & timeout handling | ✅ |
| Add retry logic (`fetchWithRetry`) | ✅ |
| Display friendly error messages | ✅ |
| Eliminate build errors (both `pytest` & `vite build`) | ✅ |
| Validate all routes | ✅ |
| Clean startup for frontend and backend | ✅ |

**Modified:** `ChatInterface.jsx`, `main.py`, `memory_db.py`, `test_mcp_gateway_skills.py`

---

## Sprint 1–3 — Persistent Memory & Digital Twin (Priority 1, 2) ✅

| Task | Status |
|------|--------|
| Add `session_id` to `chat_messages` table | ✅ |
| API endpoints: `GET /api/chat/sessions`, `DELETE /api/chat/sessions/{id}` | ✅ |
| Session-aware `GET /api/chat/history?session_id=` | ✅ |
| ChatGPT-style conversation sidebar in `ChatInterface.jsx` | ✅ |
| `MemoryAgent.extract_and_store_facts()` — LLM-based profile extraction | ✅ |
| Orchestrator calls `extract_and_store_facts` after every response | ✅ |
| Digital Twin dashboard (`DigitalTwinDashboard.jsx`) — profile, tasks, artifacts | ✅ (Scaffolded) |

**Modified:** `memory_db.py`, `main.py`, `ChatInterface.jsx`, `memory_agent.py`, `orchestrator.py`

---

## Sprint 4–6 — Security, Evaluation & Explainability (Priority 3, 4, 5, 6) ✅

| Task | Status |
|------|--------|
| Prompt injection detection (regex + LLM heuristic) | ✅ |
| PII sanitization on agent output | ✅ |
| HITL (Human-in-the-loop) approval flow for destructive MCP tools | ✅ |
| `SecurityDashboard.jsx` — live blocked-count, risk score | ✅ |
| `EvaluationDashboard.jsx` — accuracy, hallucination, tool success | ✅ |
| Real-time SSE stream (`/api/stream`) feeding `useAgentStore` | ✅ |
| `AgentFlowVisualizer.jsx` — A2A execution graph | ✅ |
| `ObservatoryDashboard.jsx` — unified agent telemetry hub | ✅ |
| Explainability trace in chat bubbles (reasoning trace, latency, tools) | ✅ |

**Modified:** `security.py`, `gateway.py`, `AgentFlowVisualizer.jsx`, `evaluation.py`

---

## Sprint 7–9 — Voice, Relax Mode & YouTube (Priority part of 1, 4) ✅

| Task | Status |
|------|--------|
| Web Speech API with graceful UI fallback | ✅ |
| Dynamic YouTube search embed in `YouTubeAgent` | ✅ |
| Relax Mode Pomodoro timer & wave animation | ✅ |
| Auto-switch to Relax tab on `relax` intent | ✅ |

**Modified:** `ChatInterface.jsx`, `mcp_agents.py`, `test_agents.py`

---

## Sprint 10 — Digital Twin Evolution (Priority 2) 🔨

| Task | Status |
|------|--------|
| Add study streak counter to profile/dashboard | ⬜ |
| Add "Continue Previous Work" suggestion on chat load | ⬜ |
| Add weak-topics analysis to Digital Twin | ⬜ |
| Add upcoming deadlines panel from schedules | ⬜ |
| Memory Timeline — project milestones, study sessions, knowledge growth | ⬜ |

**Files:** `DigitalTwinDashboard.jsx`, `MemoryTimeline.jsx`, `memory_db.py`, `ChatInterface.jsx`

---

## Sprint 11 — Knowledge Platform (Priority 7) ⬜

| Task | Status |
|------|--------|
| PDF/TXT/MD document upload endpoint (`POST /api/knowledge/upload`) | ⬜ |
| Chunking + keyword search in `LocalKnowledgeMCPServer` | ⬜ |
| Citation display in chat responses | ⬜ |
| Retrieved document preview UI | ⬜ |

**Files:** `local_knowledge.py`, `main.py`, `ChatInterface.jsx`

---

## Sprint 12 — Artifacts 2.0 (Priority 8) ⬜

| Task | Status |
|------|--------|
| Artifact preview with syntax-highlighted content viewer | ⬜ |
| Artifact download flow (already scaffolded) | ✅ |
| Artifact search and tag filtering | ⬜ |
| Artifact version history | ⬜ |
| Agent provenance display | ⬜ |

**Files:** `ArtifactsDashboard.jsx`, `ArtifactCard.jsx`, `ArtifactViewer.jsx`, `main.py`

---

## Sprint 13 — Gmail & Calendar MCP (Priority 9, 10) ⬜

| Task | Status |
|------|--------|
| Gmail MCP — read, summarize, draft (simulated) | ⬜ |
| Calendar MCP — create, edit, remind (simulated) | ⬜ |
| HITL approval modals before send/modify | ⬜ |

**Files:** `mcp_agents.py`, `gateway.py`, `ChatInterface.jsx`

---

## Sprint 14 — Cloud Run & Production Quality (Priority 11, 12) ⬜

| Task | Status |
|------|--------|
| Dockerfile & docker-compose.yml | ⬜ |
| `.env.example` | ⬜ |
| Health & readiness endpoints (`/healthz`, `/readyz`) | ⬜ |
| Structured logging | ⬜ |
| Global error handling | ⬜ |
| Rate limiting | ⬜ |

**Files:** `Dockerfile`, `docker-compose.yml`, `.env.example`, `main.py`

---

## Sprint 15 — Testing, Documentation & Demo Polish (Priority 13, 14, 15) ⬜

| Task | Status |
|------|--------|
| Expand pytest coverage (MCP, security, evaluation, APIs) | ⬜ |
| Generate coverage report | ⬜ |
| Update all project markdown docs | ⬜ |
| Create `DEMO_SCRIPT.md` | ⬜ |
| End-to-end demo flow verification | ⬜ |

**Files:** `backend/tests/`, `vahi_project_md_files/`

---

## Success Criteria

Before submission ensure:

- [x] No frontend build errors
- [x] No backend runtime errors
- [x] Chat and voice both functional
- [x] Persistent memory working
- [x] Digital Twin active
- [x] Explainability enabled
- [x] Evaluation visible
- [x] Security dashboard active
- [ ] All MCPs operational
- [ ] Cloud Run deployment successful
- [ ] Documentation complete
- [ ] Demo script rehearsed
