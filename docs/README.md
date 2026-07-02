# VAHI OS

VAHI OS is an AI Chief of Staff for Students: a multi-agent productivity platform that helps with study planning, assignments, email triage, calendar scheduling, coding help, research, and relaxation mode.

## Core Capabilities
- Voice and chat input
- Multi-agent orchestration
- Long-term memory
- MCP integrations
- Security guardrails
- Evaluation and observability
- Deployable web app

## Suggested Demo Flow
1. User asks for help with exams and assignments.
2. Memory Agent retrieves profile and deadlines.
3. Planner Agent creates a study plan.
4. Gmail and Calendar Agents extract and schedule tasks.
5. Research Agent fetches learning resources.
6. Evaluation Agent scores the plan.
7. Dashboard shows A2A, tool calls, and safety events.

## Folder Structure
- [architecture/ARCHITECTURE.md](architecture/ARCHITECTURE.md) — system design
- [architecture/DESIGN_SYSTEM.md](architecture/DESIGN_SYSTEM.md) — UI guidelines
- [architecture/NFR.md](architecture/NFR.md) — non-functional requirements
- [agents/AGENTS.md](agents/AGENTS.md) — agent definitions and A2A flows
- [mcp/MCP.md](mcp/MCP.md) — tool integrations and permissions
- [security/SECURITY.md](security/SECURITY.md) — guardrails and threat model
- [evaluation/EVALUATION.md](evaluation/EVALUATION.md) — quality metrics and tests
- [implementation/IMPLEMENTATION_PLAN.md](implementation/IMPLEMENTATION_PLAN.md) — roadmap and execution plan
- [implementation/PROJECT.md](implementation/PROJECT.md) — product vision and scope
- [implementation/SKILLS.md](implementation/SKILLS.md) — reusable skills library
- [user-guides/USER_PERSONAS.md](user-guides/USER_PERSONAS.md) — target users
- [user-guides/USER_FLOWS.md](user-guides/USER_FLOWS.md) — key user journeys

## Build Notes
- Keep the MVP focused on one polished end-to-end workflow.
- Show A2A, MCP, memory, security, and evaluation clearly.
- Use a clean dark glassmorphism UI with an observability dashboard.
