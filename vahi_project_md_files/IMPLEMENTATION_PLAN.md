# VAHI OS - Next Contributor Implementation Plan

> [!IMPORTANT]
> **UX Issue Note**: problem in ux fix info forwareded

This document outlines the detailed plan and steps required for the next contributor to complete the VAHI OS capstone implementation.

---

## 1. Environment & Dependency Setup
- **PyYAML Compilation Fix**: Change the pinned version in `backend/requirements.txt` from `PyYAML==6.0` to `PyYAML>=6.0.1` so it can compile on Python 3.13 without Cython errors.
- **Skills Directory Path**: Update the path resolution in `backend/services/skill_loader.py` to point to the correct folder `../../skills` relative to the script location.

## 2. Multi-Agent System (A2A Communication)
Implement and connect the remaining worker agents:
- **OrchestratorAgent**: Connect all expert agents and implement structured A2A-style messages.
- **MemoryAgent**: Enhance to track goals, strengths/weaknesses, study habits, and digital twin updates.
- **SecurityAgent**: Monitor input/output safety, prompt injection, and human-in-the-loop authorization checks.
- **EvaluationAgent**: Grades responses for accuracy, hallucination risk, and latency.
- **AssignmentCopilotAgent**: Decomposes assignments into tasks.
- **StudyMentorAgent**: Generates roadmaps, quizzes, and resources.
- **ResearchAgent**: Queries search and local knowledge.
- **GmailAgent & CalendarAgent**: Real integrations with stubs backing up local storage.
- **CodeReviewAgent & DebugAgent**: Sandboxed code validation and auto-fixing loops.

## 3. Real MCP Integration
Wire the following gateway services:
- **Filesystem MCP**: Safe read, write, search, and delete of local files.
- **GitHub MCP**: Repo structure, README, commit history, and reviews.
- **Search MCP**: Web queries via DuckDuckGo.
- **YouTube MCP**: Study playlists and learning recommendations.
- **Local Knowledge MCP**: Ingest PDFs/text and perform semantic Q&A search.

## 4. Human-In-The-Loop (HITL) Validation
- Intercept sensitive gateway actions (GitHub commit, file deletion, email send, calendar modification).
- Return a `requires_confirmation` response to the frontend if `confirmed: true` is missing.
- Add confirmation modal UI elements to the chat dashboard.

## 5. UI observatory & Dashboards
- **Chat History Sidebar**: Add conversation creation, search, renaming, and deletion.
- **Digital Twin**: Evolve visual cards to show progress, streaks, weak topics, and timeline.
- **Security Dashboard**: Evolve charts for blocked injections and approvals.
- **Evaluation Dashboard**: Evolve latency, accuracy, and confidence metrics over time.
