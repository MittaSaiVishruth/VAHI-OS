You are working on the VAHI OS repository.

VAHI OS is an AI Chief of Staff for Students. The project must be built as a production-style multi-agent system with strong documentation, strong UX, visible agent execution, artifacts, security, evaluation, and MCP integrations.

Your task is to implement and finish the repository so it can be submitted as a Kaggle capstone project.

Do not redesign the system. Do not create a different product. Extend the current VAHI OS architecture and make it fully working, polished, and demo-ready.

PRIMARY GOAL
Build a capstone-quality web application that clearly demonstrates:
- multi-agent systems
- MCP servers
- agent skills
- security features
- evaluation
- deployability
- A2UI / observability
- persistent artifacts
- a compelling student productivity story

PRODUCT STORY
VAHI OS helps students manage assignments, study plans, code work, research, email, calendar, and project artifacts from one AI operating system. It should feel like an AI chief of staff that remembers the student, plans work proactively, and stores generated outputs as artifacts.

NON-NEGOTIABLE RULES
- Do not hardcode secrets.
- Do not break the existing architecture.
- Do not replace the frontend stack.
- Do not remove existing features unless they are broken and need a fix.
- Do not build random extra features that do not improve the rubric.
- Do not create a chatbot-only experience.
- Every important action must be explainable, traceable, and visible in the UI.

RUBRIC TARGETS
The implementation must clearly demonstrate:
1. Multi-agent system
2. MCP servers
3. Agent skills
4. Security features
5. Evaluation
6. Deployability
7. Strong UI/UX
8. Good documentation
9. Strong project story

CORE FEATURE SET TO COMPLETE

1. MULTI-AGENT SYSTEM
Implement and connect these agents:
- Orchestrator Agent
- Memory Agent
- Security Agent
- Evaluation Agent
- Assignment Copilot Agent
- Study Mentor Agent
- Research Agent
- Gmail Agent
- Calendar Agent
- Task Agent
- Coding Agent
- Code Review Agent
- Debug Agent
- YouTube Learning Agent

Each agent must have:
- purpose
- responsibilities
- inputs
- outputs
- failure modes
- tools used
- evaluation criteria
- security notes

Agents must communicate through A2A-style structured messages rather than direct ad hoc calls.

2. MCP LAYER
Implement and wire the MCP layer in this order:
- Filesystem MCP
- GitHub MCP
- Search MCP
- YouTube MCP
- Local Knowledge MCP

MCP gateway requirements:
- one unified gateway
- validation before execution
- permission checks
- safe error handling
- standard response format
- logging for every tool call

Filesystem MCP:
- safe read/write/list/search
- path traversal protection
- only allow access to safe storage roots
- support artifacts
- support generated files

GitHub MCP:
- read repo structure
- read README/docs
- read issues/commits
- summarize repository health
- support code review workflows

Search MCP:
- must be free
- use DuckDuckGo or another free option
- no paid keys
- return title, URL, snippet, source
- support research and study queries

YouTube MCP:
- free search method
- return title, channel, URL, duration if available, and snippet
- support study and relax mode

Local Knowledge MCP:
- ingest PDFs, markdown, txt, and code
- chunk documents
- index documents
- semantic search
- retrieve top-k relevant chunks
- support reindexing and deletion
- support Q&A over uploaded files and artifacts

3. AGENT SKILLS
Create a skills system with files like:
- study_planning.skill.yaml
- assignment_analysis.skill.yaml
- research.skill.yaml
- code_review.skill.yaml
- github_review.skill.yaml
- interview_prep.skill.yaml
- resume_review.skill.yaml

Each skill file must include:
- name
- description
- inputs
- outputs
- steps
- evaluation criteria
- fallback behavior

4. SECURITY
Implement a security gateway and security dashboards.

Security must include:
- prompt injection detection
- permission checks
- human-in-the-loop confirmation for sensitive actions
- tool validation
- memory isolation
- MCP request validation
- secure file handling
- audit logs

Sensitive actions requiring user confirmation:
- send email
- create calendar event
- commit or write to GitHub
- delete files
- any destructive or external side effect

5. EVALUATION
Implement a real evaluation pipeline.

Track:
- response quality
- memory recall
- tool correctness
- hallucination risk
- confidence score
- success/failure state
- latency

Evaluation should be visible in the UI.

6. ARTIFACTS
Create a persistent artifacts system.

Artifacts should store:
- title
- type
- agent name
- source tools
- evaluation score
- created timestamp
- file path
- content preview

Artifacts must be visible in the frontend and saved in backend storage.

7. A2UI / UI OUTPUT
Do not only print final chat responses.

The frontend must show:
- chat responses
- agent observatory
- active agents
- agent traces
- A2A flow
- memory timeline
- evaluation dashboard
- security dashboard
- MCP activity
- artifacts list
- artifact viewer
- knowledge retrieval results

8. VOICE + CHAT
Support both chat and voice entry.
For voice:
- show transcript
- show confidence
- confirm transcript before execution when confidence is uncertain
- handle speech-to-text correction gracefully

9. MEMORY / DIGITAL TWIN
The Memory Agent should store:
- goals
- study patterns
- course list
- preferences
- strengths
- weaknesses
- project history
- artifact history

Create a student digital twin dashboard:
- current goal
- progress
- weak topics
- habits
- study plan state
- active projects

10. DEPLOYMENT READINESS
Prepare the app for deployment with:
- environment variables
- Docker support
- Cloud Run readiness
- health endpoints
- clear run instructions
- clean build
- no secrets committed

11. DOCUMENTATION
Create or update:
- README.md
- PROJECT.md
- ARCHITECTURE.md
- AGENTS.md
- MCP.md
- SECURITY.md
- EVALUATION.md
- MODEL_HARNESS.md
- PERFORMANCE.md
- A2UI.md
- NFR.md
- USER_PERSONAS.md
- USER_FLOWS.md
- OUT_OF_SCOPE.md
- IMPLEMENTATION_PLAN.md
- DESIGN_SYSTEM.md
- DEPLOYMENT.md
- TESTING.md
- DEMO_SCRIPT.md

12. CODE QUALITY
Use:
- modular code
- clean function names
- comments where helpful
- reusable services
- centralized config
- consistent error handling
- no duplicate logic

IMPLEMENTATION ORDER
Follow this order:
1. Fix repo errors and build issues
2. Implement Filesystem MCP + Artifacts
3. Implement GitHub MCP
4. Implement Search MCP
5. Implement YouTube MCP
6. Implement Local Knowledge MCP
7. Implement skills system
8. Implement evaluation system
9. Implement security system
10. Implement observability and A2UI
11. Improve frontend polish
12. Prepare deployment docs
13. Final test pass

DELIVERABLES FROM YOU
When complete, report:
- files created
- files modified
- what works now
- what is still incomplete
- how to run locally
- how to test each MCP
- how to verify the UI
- any blockers

Start by inspecting the repository and fixing any broken frontend/backend issues before adding new features.