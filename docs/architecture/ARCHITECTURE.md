# VAHI OS Architecture

## High-Level Layout
- Frontend web app with chat, voice, and dashboard views
- Orchestrator Agent for routing
- Specialized agents for planning, memory, coding, research, productivity, and security
- MCP tools for Gmail, Calendar, GitHub, Browser, and Filesystem
- Persistent database for memory and logs
- Evaluation and observability layer

## Data Flow
1. User request enters chat or voice interface.
2. Orchestrator classifies intent.
3. Memory Agent loads relevant context.
4. Specialist agents collaborate through A2A messages.
5. MCP tools fetch or write data.
6. Security Agent blocks unsafe actions.
7. Evaluation Agent scores the result.
8. UI renders the response and dashboard metrics.

## Recommended Tech Stack
- Frontend: Next.js or React
- Backend: Python FastAPI
- Orchestration: ADK / agent framework
- DB: Supabase / PostgreSQL
- Memory: vector store or relational tables
- Auth: OAuth for Gmail, Calendar, GitHub
- Deployment: Cloud Run or similar container platform

## Google ADK Integration
To comply with the Google Agentic ADK patterns while preserving our robust custom tools and observability logic:
- Core agents (`OrchestratorAgent`, `PlannerAgent`, `MemoryAgent`) are wrapped in ADK-compliant classes inside `backend/adk/`.
- The `ADKRunner` serves as the primary entry point in `main.py`, seamlessly delegating to the `ADKRootAgent`.
- This ensures all existing UI streaming, security policies, and memory extractions remain functional, while standardizing the invocation pipeline to match ADK requirements.

## Notes
- Keep agents small and composable.
- Keep tool access explicit.
- Log every important step.
