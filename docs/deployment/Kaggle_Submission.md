# VAHI OS - Agentic AI Hackathon Submission

## 1. Project Overview
**VAHI OS** is a specialized "AI Chief of Staff" designed to eliminate the context-switching fatigue students face by unifying their scheduling, studying, coding, and relaxation tools. Instead of relying on a simple chatbot, VAHI OS runs on a robust multi-agent architecture built upon the **Google Agentic Engineering** orchestrator-worker pattern. 

## 2. Core Architecture
The system consists of a centralized orchestrator interacting with multiple domain-expert agents:
- **Orchestrator Agent**: Inspects intent, manages context, and delegates tasks via a custom message bus.
- **Security Agent**: Monitors for prompt injections and sanitizes PII locally before tasks are processed.
- **Memory Agent**: Uses a SQLite-based long-term memory to keep track of a student's profile, major, active tasks, and upcoming schedules.
- **Evaluation Agent**: Analyzes the multi-agent pipeline using LLM-as-a-judge to grade accuracy and hallucination rates in real-time.
- **Worker Agents**:
  - `CodingAgent`: Sandboxed code generation and execution, with a self-debugging loop.
  - `PlannerAgent`: Converts assignment prompts into scheduled calendar blocks.
  - `SearchAgent` & `YouTubeAgent`: Mock integrations for external data discovery and study/relax mode.

## 3. Sandboxed Execution & MCP Integrations
VAHI OS utilizes Python's `subprocess` and isolated directories to execute user-generated code securely. The backend also ships with stubs for Model Context Protocol (MCP) integrations for GitHub (to commit code) and Calendar (to schedule study blocks automatically).

## 4. Observatory & Tracing
All agent-to-agent (A2A) communications are persisted to a database and streamed in real-time via Server-Sent Events (SSE). The frontend Observatory Dashboard provides students with live logs, latency metrics, and LLM evaluation grades to ensure the agents remain transparent and reliable.

## 5. Built With
- **Backend**: FastAPI, Python 3.11, SQLite
- **Frontend**: React, Vite, CSS Glassmorphism
- **AI Models**: Google Gemini via `google-generativeai` (fallback to Simulation rules)
