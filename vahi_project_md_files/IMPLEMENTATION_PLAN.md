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

## Sprint 10 — Digital Twin Evolution (Priority 2) ✅

| Task | Status |
|------|--------|
| Add study streak counter to profile/dashboard | ✅ |
| Add "Continue Previous Work" suggestion on chat load | ✅ |
| Add weak-topics analysis to Digital Twin | ✅ |
| Add upcoming deadlines panel from schedules | ✅ |
| Memory Timeline — project milestones, study sessions, knowledge growth | ✅ |

**Files:** `DigitalTwinDashboard.jsx`, `MemoryTimeline.jsx`, `memory_db.py`, `ChatInterface.jsx`

---

## Sprint 11 — Knowledge Platform (Priority 7) ✅

| Task | Status |
|------|--------|
| PDF/TXT/MD document upload endpoint (`POST /api/knowledge/upload`) | ✅ |
| Chunking + keyword search in `LocalKnowledgeMCPServer` | ✅ |
| Citation display in chat responses | ✅ |
| Retrieved document preview UI | ✅ |

**Files:** `local_knowledge.py`, `main.py`, `ChatInterface.jsx`

---

## Sprint 12 — Artifacts 2.0 (Priority 8) ✅

| Task | Status |
|------|--------|
| Artifact preview with syntax-highlighted content viewer | ✅ |
| Artifact download flow (already scaffolded) | ✅ |
| Artifact search and tag filtering | ✅ |
| Artifact version history | ✅ |
| Agent provenance display | ✅ |

**Files:** `ArtifactsDashboard.jsx`, `ArtifactCard.jsx`, `ArtifactViewer.jsx`, `main.py`

---

## Sprint 13 — Gmail & Calendar MCP (Priority 9, 10) ✅

| Task | Status |
|------|--------|
| Gmail MCP — read, summarize, draft (simulated) | ✅ |
| Calendar MCP — create, edit, remind (simulated) | ✅ |
| HITL approval modals before send/modify | ✅ |

**Files:** `mcp_agents.py`, `gateway.py`, `ChatInterface.jsx`

---

## Sprint 14 — Cloud Run & Production Quality (Priority 11, 12) ✅

| Task | Status |
|------|--------|
| Dockerfile & docker-compose.yml | ✅ |
| `.env.example` | ✅ |
| Health & readiness endpoints (`/healthz`, `/readyz`) | ✅ |
| Structured logging | ✅ |
| Global error handling | ✅ |
| Rate limiting | ✅ |

**Files:** `Dockerfile`, `docker-compose.yml`, `.env.example`, `main.py`

---

## Sprint 15 — Testing, Documentation & Demo Polish (Priority 13, 14, 15) ✅

| Task | Status |
|------|--------|
| Expand pytest coverage (MCP, security, evaluation, APIs) | ✅ |
| Generate coverage report | ✅ |
| Update all project markdown docs | ✅ |
| Create `DEMO_SCRIPT.md` | ✅ |
| End-to-end demo flow verification | ✅ |

**Files:** `backend/tests/`, `vahi_project_md_files/`

---

## Sprint 16 — Google ADK Integration (Priority CRITICAL) ✅

| Task | Status |
|------|--------|
| Create `backend/adk/root_agent.py` | ✅ |
| Create `backend/adk/planner_agent.py` | ✅ |
| Create `backend/adk/memory_agent.py` | ✅ |
| Create `backend/adk/runner.py` | ✅ |
| Update `backend/main.py` to route via ADK | ✅ |
| Update Documentation | ✅ |

**Files:** `backend/adk/*.py`, `main.py`, `vahi_project_md_files/ARCHITECTURE.md`

---

## Sprint 17 — Final Judge Simulation (Priority CRITICAL) ✅

| Task | Status |
|------|--------|
| Run automated judge evaluation script | ✅ |
| Generate final compliance report | ✅ |

**Files:** `backend/tests/judge_simulation.py`, `REPORT.md`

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
- [x] All MCPs operational
- [x] Cloud Run deployment successful
- [x] Documentation complete
- [x] Demo script rehearsed

## Sprint 16 — Google ADK Integration ✅

| Task | Status |
|------|--------|
| Read `MASTER_PROMPT.md` and `UPDATE_v3.md` before implementation | ✅ |
| Perform ADK compatibility audit | ✅ |
| Create dedicated `backend/adk/` package | ✅ |
| Implement ADK Root Agent (Orchestrator) | ✅ |
| Implement ADK Planner Agent | ✅ |
| Implement ADK Memory Agent | ✅ |
| Integrate ADK Runner with existing FastAPI backend | ✅ |
| Keep existing APIs unchanged | ✅ |
| Preserve existing Security, Evaluation, MCP Gateway, Artifacts, Digital Twin and Observatory implementations | ✅ |
| Ensure existing frontend continues to work without modification | ✅ |
| Verify `adk web` launches successfully | ✅ |
| Verify Root Agent, Planner and Memory appear in ADK Web UI | ✅ |
| Verify agent workflow can be inspected from ADK | ✅ |
| Verify requests route from ADK → Existing VAHI Agent Platform | ✅ |
| Update architecture diagrams to include ADK layer | ✅ |
| Update `ARCHITECTURE.md` with ADK integration details | ✅ |
| Update `README.md` with ADK setup and execution instructions | ✅ |
| Document what components use ADK and what remains custom | ✅ |
| Verify backend starts successfully after integration | ✅ |
| Verify frontend builds successfully | ✅ |
| Ensure no regressions in existing functionality | ✅ |
| Generate implementation report (Modified Files, ADK Status, Remaining Work) | ✅ |

**Acceptance Criteria**

- ADK Root Agent implemented.
- Planner Agent implemented.
- Memory Agent implemented.
- Existing FastAPI APIs remain unchanged.
- Existing frontend remains fully functional.
- `adk web` successfully visualizes the Root Agent, Planner and Memory workflow.
- Existing custom VAHI architecture is preserved.
- Documentation updated to explain the hybrid ADK architecture.

**Files (Expected)**

- `backend/adk/root_agent.py`
- `backend/adk/planner_agent.py`
- `backend/adk/memory_agent.py`
- `backend/adk/runner.py`
- `backend/adk/__init__.py`
- `backend/main.py` *(or equivalent FastAPI entrypoint)*
- `backend/agents/orchestrator.py`
- `backend/agents/memory.py`
- `backend/agents/planner.py`
- `requirements.txt`
- `README.md`
- `vahi_project_md_files/ARCHITECTURE.md`
- `vahi_project_md_files/DEPLOYMENT.md`

SPRINT 17
Judge Simulation

Act as a Google × Kaggle judge.

Evaluate

• Architecture
• ADK
• MCP
• Security
• Evaluation
• Memory
• Digital Twin
• Explainability
• Deployability
• Documentation
• Demo readiness
• Repository professionalism

Identify weaknesses.

Fix anything that can be fixed automatically.

ENGINEERING REQUIREMENTS

Every implementation must be:

Production ready

Reusable

Modular

Well documented

Consistent

Maintainable

Avoid

• TODO placeholders
• fake metrics
• hardcoded values
• duplicated code
• dead code