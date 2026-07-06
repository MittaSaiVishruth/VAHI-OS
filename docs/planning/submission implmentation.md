1. CATEGORY2_IMPLEMENTATION.md

This document should map every rubric item to concrete implementation work.

Section A – Repository Security (Highest Priority)

Tasks:

Remove all API keys and secrets from the current repository.
Purge .env from Git history.
Rotate Google/Gemini credentials.
Add .env.example.
Strengthen .gitignore.
Verify the repository is secret-free using a secret scanner.

Acceptance:

git grep finds no secrets.
git log --all -- backend/.env returns nothing.
.env.example contains placeholders only.
Section B – Google ADK

Tasks:

Replace wrapper implementations with actual ADK SDK agents.
Ensure the Root Agent is a real ADK Agent.
Convert Planner and Memory into ADK agents.
Launch adk web.
Verify the agent graph is visible.
Keep existing FastAPI APIs unchanged.
Preserve the current frontend.

Acceptance:

ADK Web UI launches.
Root Agent, Planner, and Memory appear.
Requests execute through ADK into the existing VAHI platform.
Section C – MCP

Tasks:

Replace any custom mock MCP implementation with at least one official MCP SDK server (e.g., FastMCP for Filesystem).
Verify tool invocation.
Verify MCP calls appear in Observatory.

Acceptance:

At least one real MCP server is running.
Runtime traces show MCP activity.
Section D – Security

Tasks:

Strengthen prompt injection detection.
Add tool permission middleware.
Validate MCP requests.
Implement audit logging.
Surface real security events in the dashboard.
Demonstrate the flow live.

Acceptance:

Security dashboard shows backend-generated events.
Demo includes a blocked or gated request.
Section E – Evaluation

Tasks:

Replace placeholders with runtime metrics.
Compute confidence, latency, tool usage, memory usage, hallucination risk, and response quality.
Persist evaluation data.
Display metrics in the Evaluation Dashboard.

Acceptance:

All metrics originate from backend execution.
Section F – Skills

Tasks:

Load YAML skill definitions dynamically.
Execute them during runtime.
Add automated tests verifying execution.

Acceptance:

Logs and tests confirm skill execution.
Section G – Documentation (Category 2)

Tasks:

Create a single top-level README.md.
Embed the architecture diagram.
Move detailed documentation into docs/.
Add setup instructions.
Add .env.example.
Remove repository bloat.

Acceptance:

README is the primary entry point.
All links work.
No .venv, node_modules, or bundled Node runtimes remain.
2. IMPLEMENTATION_CHECKLIST.md

Organize the work into execution phases:

Phase 1 – Security & Repository Cleanup

Secrets removed.
Git history cleaned.
Repository reorganized.
.gitignore updated.

Phase 2 – ADK

ADK audit.
Root Agent migrated.
Planner migrated.
Memory migrated.
ADK Web UI verified.

Phase 3 – MCP

Official FastMCP server integrated.
Tool calls verified.
Observatory updated.

Phase 4 – Security

Injection detection.
Permission gating.
Audit logs.
Demo scenario.

Phase 5 – Evaluation

Runtime metrics.
Dashboard wiring.
Persistence.

Phase 6 – Skills

Runtime loading.
Execution tests.

Phase 7 – Documentation

README.
Diagrams.
Setup.
Architecture.
Deployment.

Phase 8 – Validation

Backend.
Frontend.
Docker.
Cloud Run.
ADK.
MCP.
Demo rehearsal.

Each phase should have:

Objectives
Acceptance criteria
Files expected to change
Verification steps
3. GITHUB_COPILOT_MASTER_PROMPT.md

The prompt should instruct Copilot to:

Read MASTER_PROMPT.md, UPDATE_v3.md, and IMPLEMENTATION_PLAN.md.
Audit the current repository before making changes.
Use the uploaded current repository as the baseline.
Complete the remaining Category 2 implementation tasks in phases.
Never redesign the architecture.
Never duplicate functionality.
Build the frontend and run the backend after each phase.
Update documentation as code changes are made.
Produce a completion report after every phase.

It should explicitly require:

Verification that ADK uses the official SDK.
Verification that at least one official MCP server is running.
Removal of secrets and repository bloat.
Runtime verification of Security, Evaluation, and Skills.
End-to-end testing after each phase.
Priority Order

Given the current state of your repository, I would tackle the work in this order:

Repository security and cleanup (submission blocker).
Google ADK integration and verification.
Official MCP server integration.
Security runtime implementation.
Evaluation runtime implementation.
Skills runtime loading and tests.
Documentation restructuring.
Full system validation, Cloud Run deployment, and demo rehearsal.