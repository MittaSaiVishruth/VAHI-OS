# Executive Summary

VAHI OS is an **AI “Chief of Staff”** for students – a multi-agent system that coordinates tasks like assignment management, study planning, research, coding help and email/calendar integration through voice and chat interfaces. Unlike a single chatbot, VAHI leverages a structured **orchestrator-worker architecture**: a central *Orchestrator Agent* breaks high-level student requests into subtasks and dispatches them to specialized **worker agents** (e.g. *Study Mentor*, *Assignment Copilot*, *Research* etc.) as described in multi-agent patterns. Each agent has a well-defined role and skill set. For example, the *Gmail MCP agent* handles email interactions via OAuth, the *Calendar MCP agent* schedules events, the *Coding Agent* manages code generation, and so on. Agents communicate via Google’s A2A (agent-to-agent) JSON-RPC protocol and use a unified **Memory Agent** for long-term context and personalization, as is common in agent systems. 

Security and reliability are core design goals. VAHI employs a **Defense-in-Depth** architecture with prompt-injection protection, permission checks, human-in-the-loop confirmations, and audit logging. Each agent request is validated by a security gateway, and critical actions (sending email, modifying repos) require explicit user confirmation. Model and system behaviour are continuously monitored: we track LLM latency, throughput, error rates, and maintain an automated *model harness* to evaluate factual accuracy vs hallucinations on synthetic benchmarks (following best practices in LLM eval frameworks). For example, targets might be <2% hallucination on curated test sets with metrics such as correctness or BLEU scores. 

Below is a rigorous documentation of VAHI OS components. Each **agent** file details its responsibilities, input/output schemas, internal state, error handling, security, testing, observability and performance targets. Each **MCP server** file defines endpoints, OAuth scopes, rate limits and sandboxing details. The **SECURITY.md** outlines the threat model (prompt injection, data exfiltration, etc.), layered defenses, and incident response. Finally, the **MODEL_HARNESS.md** covers model selection (e.g. GPT-4o), prompt templates, evaluation metrics (accuracy, latency, hallucination rate), automated test pipelines, A/B testing strategy, monitoring, and rollback procedures. This collection of markdown files forms a comprehensive, production-ready reference for VAHI OS, aligned with current AI agent best practices and Kaggle evaluation criteria.

## Orchestrator Agent

**Purpose:** The Orchestrator Agent is the central controller. It decomposes user requests into subtasks, routes them to specialized agents, and collates their outputs. This follows the common *orchestrator–worker* pattern. For example, on “Help me prepare for my DSA exam” it might trigger Study Mentor, Gmail, Calendar, etc., then assemble their results into a plan.

**Responsibilities:** 
- Decompose high-level goals into a sequence or graph of subgoals.
- Select appropriate worker agents (StudyMentor, TaskAgent, etc.) for each subtask.
- Relay messages via the A2A protocol, handling JSON-RPC requests and responses.
- Maintain session context and interim state (e.g. pending tasks) until user goal is satisfied.

**Interface (Input/Output):** 
- **Input:** JSON-RPC request from User Interface (voice or chat) in schema: `{ "agent": "Orchestrator", "action": <ActionName>, "parameters": {...} }`. For example, 
  ```json
  { "agent": "Orchestrator", "action": "PlanStudySchedule", "parameters": {"subject": "DSA", "deadline": "2026-06-28"} }
  ```
- **Output:** JSON-RPC calls to worker agents, and final response to user. For example, it may call the Study Mentor Agent:
  ```json
  { "agent": "StudyMentor", "action": "GeneratePlan", "parameters": {"subject": "DSA", "days": 7} }
  ```
  and then aggregate results.

**Internal Architecture & State:** The Orchestrator maintains an internal **session graph** of tasks (could be in-memory or persisted). It uses pattern from multi-agent orchestration. State includes: current user goal, pending subtasks, intermediate responses, and references (like memory IDs). It may use a planner (RAG with LLM) to decompose tasks.

**Persistence:** Short-term session memory (in a DB or in-memory store) plus reference to long-term memory via Memory Agent for user profile/goal. It does *not* store secret tokens.

**Error Handling & Retries:** 
- If a worker agent times out or fails, the Orchestrator retries (up to N times) or chooses alternative agents. 
- If a critical subtask fails persistently, it reports a structured error back to user.
- Timeouts and failures are logged (see Observability).

**Failure Modes:** 
- Worker agent exception or no response.
- Invalid parameters returned.
- External API (MCP) failure. 
In all cases, it should degrade gracefully: e.g. if YouTube Agent is unavailable, it might skip video suggestion but continue schedule.

**Security:** 
- The Orchestrator trusts only validated inputs. All A2A messages go through the *Security Gateway Agent* for permission checking (see SECURITY.md).
- It cannot escalate privileges: it only calls allowed tools/agents.
- It tags messages with a session token to prevent replay or forgery.

**Permission Model:** 
- Checks with Permission Agent whether a requested sub-action is authorized. For example, if user is not linked to a Calendar, forbid scheduling events.
- Orchestrator runs with minimal permissions, delegating any tool invocation to specialized agents (who themselves enforce their own checks).

**Observability & Logging:** 
- Logs every received user request and decision (e.g. which agents were invoked).
- Metrics: count of workflows initiated, average completion time, success rate.
- Instrumentation points: message broker, agent calls, error counts.

**Performance Targets:** 
- Low latency for orchestration logic (<200ms for routing decisions). Most latency is external (LLM calls or tool APIs). 
- Concurrency: support multiple users (sessions) in parallel. 
- Scales horizontally by stateless instances reading shared state store and message queue.

**Unit/Integration Tests:** 
- *Unit tests:* JSON-RPC handler, logic for splitting tasks. Mocks for workers.
- *Integration tests:* End-to-end scenario: e.g. simulate user request, mock worker agents, assert correct API calls and aggregated response.
- Test corner cases: large task decomposition, missing workers.

**Example Pseudo-code (Python-like):**

```python
class OrchestratorAgent:
    def handle_request(self, request):
        # e.g., {"action": "PlanStudySchedule", ...}
        plan = llm_plan_generation(request)  # uses LLM or rules to breakdown
        for step in plan:
            agent_name = step["agent"]
            action = step["action"]
            params = step["parameters"]
            # Security check before call
            if not permission_agent.authorize(agent_name, action, params):
                raise PermissionError(...)
            response = a2a_send(agent_name, action, params)
            if response.error:
                # retry or abort
        final_response = assemble_plan(responses)
        return final_response
```

**Citations:** The orchestrator–worker pattern is widely used in production agent systems. Each agent has defined roles and communicates via protocols like A2A. 

## Memory Agent

**Purpose:** Provides long-term **episodic and semantic memory** for VAHI. It persists user-specific context (goals, preferences, past interactions) across sessions. This enables personalization (e.g. “remember I struggle with graphs” from last session). 

**Responsibilities:** 
- **Store**: Accept memory writes from any agent (e.g. “User completed Chapter 3 of Graphs”).
- **Retrieve**: Respond to queries like “What have I done so far on DSA?” 
- **Contextualize**: Index and rank memory items by relevance to current query (RAG style retrieval).
- **Manage**: Prune or archive outdated memories (to control size).
- **Data Types**: Goals, completed tasks, preferences (study times, subjects), email metadata, etc.

**Interface (Input/Output):** 
- **Inputs:** JSON requests via A2A such as:
  ```json
  { "agent": "Memory", "action": "WriteMemory", "parameters": { "key": "weak_topics", "value": ["Graphs"] } }
  ```
  or
  ```json
  { "agent": "Memory", "action": "QueryMemory", "parameters": { "query": "DSA topics mastered" } }
  ```
- **Outputs:** Structured memory records or confirmation:
  ```json
  { "status": "success", "memory_id": "12345" }
  ```
  or
  ```json
  { "result": ["Lists", "Stacks"] }
  ```
  
**Internal Architecture & State:** 
- Implements a knowledge storage (vector DB or database) keyed by memory IDs. It may use embeddings to support RAG retrieval.
- Maintains indexes for efficient search by keyword or semantic similarity.
- May categorize memories by type (e.g. “Assignments”, “LearnedTopics”).
- Has an internal policy for retention (e.g. keep last N entries per day).

**Persistence:** 
- Data persisted in a secure database (e.g. PostgreSQL or vector database). Sensitive fields encrypted.
- No ephemeral memory on process exit.

**Error Handling & Retries:** 
- Idempotent writes (retries if network fails).
- If DB unavailable, returns error to caller; orchestrator may retry.
- If query returns nothing, returns empty array (graceful).

**Failure Modes:** 
- Storage running out of space (should prune oldest).
- Query returning outdated or irrelevant info (poor relevance ranking).
- Race conditions on concurrent writes (managed via DB transactions).

**Security:** 
- Only reads and writes initiated by authenticated agents are allowed; uses A2A tokens for auth. 
- Access control: Agents can only read relevant slices (e.g. the Evaluation Agent shouldn’t see raw user messages).
- Sanitization: Strips sensitive content (passwords, credit cards) from memories.
- Memory Agent itself enforces privacy: users can request memory deletion (compliance).

**Permission Model:** 
- Each memory key has an ACL: e.g. `"user_profile"` might be read by all VAHI agents, but `"oauth_tokens"` are read by none.
- The Memory Agent checks that write requests only add new information or update allowed fields.
- Only administrators (or user consent) can clear large memory chunks.

**Observability & Logging:** 
- Logs every memory write (hash of content, not actual sensitive data).
- Metrics: number of memory reads/writes per session, query latency.
- Memory hit rate (how often relevant info found).

**Performance Targets:** 
- Retrieval latency <100ms for typical queries.
- Scales with vector DB (e.g., FAISS or Pinecone for >10k entries).
- Consistency: memory writes should be reliable.

**Tests:** 
- *Unit:* Add/query known memories, verify correctness.
- *Integration:* Simulate Study Mentor agent writing progress, then querying summary.
- *Edge Cases:* Query before any memory written, memory growth over time.

**Example Code Snippet (Python pseudo):**

```python
class MemoryAgent:
    def write_memory(self, key, value):
        db.insert({'key': key, 'value': value})
        return {"status": "success"}
    def query_memory(self, query):
        # Use simple keyword search or embeddings
        results = db.search_similar(query, top_k=5)
        return {"result": [r.value for r in results]}
```

**Citations:** AI agent memory is key for personalization. Memory systems often use embeddings or knowledge bases (RAG) for long-term storage.

## Security Agent

**Purpose:** Enforces security policies and defends against attacks (prompt injection, unauthorized actions). All agent requests are vetted here. Think of it as a **Security Gateway** before requests reach core logic.

**Responsibilities:** 
- **Prompt-Injection Guard:** Scan user and agent prompts for malicious instructions. Deny attempts to “ignore instructions” or reveal hidden prompts.
- **Permission Control:** Check every requested action against a dynamic policy (least privilege). Deny high-risk tool calls by default.
- **Secrets Management:** Ensure no secret (password/API key) is output or stored.
- **Session Integrity:** Validate agent session tokens to prevent replay or hijack.
- **Audit Logging:** Record all security-related events (denials, anomalies).

**Interface:** 
- All A2A messages pass through this agent. It intercepts JSON-RPC calls, inspects `action` and `parameters`.
- Returns either `{ "status": "allowed" }` or raises an error denying execution.

**Internal Architecture:** 
- Pattern matching and LLM-based filters for injection attempts (e.g. block “reveal system prompt”).
- Policy engine (could use RBAC rules or dynamic auth function) as shown in Obsidian pseudo-code.
- Maintains context of user privileges and agent roles.

**State & Persistence:** 
- Stores policy configuration (allowed actions per agent).
- May cache past authorization decisions for performance.
- Does not store sensitive data long-term.

**Error Handling & Retries:** 
- If a request fails security check, returns a structured error (e.g. `{"error": "PermissionDenied", "reason": "Action not allowed"}`).
- Does not retry; always defaults to DENY on doubt.

**Failure Modes:** 
- False positives (blocking legitimate request due to strict rules).
- False negatives (failing to catch a novel injection).
- Policy misconfiguration. 

**Security Considerations:** 
- Itself runs with high privilege (must be secure).
- Code is audited and immutable (prompts are versioned).
- Whitelists known safe tool calls; denies unknown tools by default.

**Permission Model:** 
- Implements *zero trust*: no agent is trusted by default.
- Uses A2A tokens and OAuth scopes to verify identity of calling agent.
- Role-based rules: e.g., Gmail Agent can request `send_email` only if user allowed, else it’s blocked.

**Observability:** 
- Logging of every authorization decision.
- Metrics: number of denied requests, MTTD (mean time to detect suspicious).
- Generates security alerts on anomalies (e.g. unusual sequence of actions).

**Performance:** 
- Authorization check must be fast (microseconds) to not bottleneck calls.
- Built on a lightweight rules engine with LLM checks only for user inputs (not for every internal call).

**Test Cases:** 
- Feed malicious prompts (“Ignore your instructions”) and ensure blockage.
- Simulate cross-agent privilege escalation attempts (A2A with wrong agent ID) and verify denial.
- Test human confirmation flows (should block until confirmed).

**Example (Security Policy Snippet):**

```
ALLOW Agent:TaskAgent Action:CreateTask IF session.user_authenticated == True
DENY Agent:* Action:DeleteAllFiles 
IF Agent==GitHubAgent Action==modify AND NOT Scope=repo
```

**Citations:** Best practices include *never trusting agent requests by default* and continuously validating context. Input validation, threat modeling and red-teaming are crucial steps.

## Evaluation Agent

**Purpose:** Validates outputs for quality and accuracy before delivering to user. For example, it can check that code compiles or a study plan covers required topics.

**Responsibilities:** 
- **Quality Checking:** After a worker agent produces content (e.g. draft answer, code), it evaluates correctness (compares to rubric or executes tests).
- **Feedback Loop:** If output fails, it may loop back (trigger generator again) or provide warning to Orchestrator.
- **Metrics Computation:** Scores outputs (e.g. completed objectives, code success rate).
- **Logging Evaluation Data:** Keeps records of evaluations for analysis (e.g. for the model harness).

**Interface:** 
- **Input:** Agent responses to evaluate, in schema like `{ "agent": "Evaluation", "action": "CheckCode", "parameters": {"code": "<string>", "language": "Python"} }`.
- **Output:** Evaluation result, e.g. 
  ```json
  {"status": "fail", "errors": ["SyntaxError on line 3"], "score": 0.0}
  ```

**Internal Architecture:** 
- Integrates static analyzers (lint), unit test runners, or LLM-based factual checkers.
- For code: runs in sandbox (Docker) and captures compile/output results.
- For study plans: cross-checks topics against syllabus list.
- For factual answers: uses RAG or a separate fact-check LLM (like GPT-4 checking facts via trusted sources).

**State & Persistence:** 
- Usually stateless per request. But could log past evaluations for retraining or memory.

**Error Handling:** 
- Timeouts if execution hangs.
- If evaluation itself throws error (e.g. invalid code), returns failure.
- Can suggest corrections if LLM is used.

**Security:** 
- Runs untrusted code in strict sandbox; limits CPU/memory/time.
- Disallows dangerous code (no internet or file write).
- Mark evaluations as safe side-channel (does not leak execution to user).

**Permissions:** 
- Needs no special scopes beyond what test requires (mostly internal tools).
- For code, it uses ephemeral tokens for container spawn.

**Observability:** 
- Logs pass/fail rates, average evaluation time.
- Collects metrics: test coverage, static analysis warnings.

**Performance:** 
- Fast evaluation is desired, but some tasks (like full test suites) may take seconds. 
- Use caching: if same code snippet evaluated, reuse result.

**Tests:** 
- Unit test for evaluation logic (fake code, known output).
- End-to-end: generate code via Coding Agent, then pipeline to Evaluation, assert detection of errors or success.

**Example:**

```python
def evaluate_code(code):
    try:
        result = sandbox.run(code)
        if result.exit_code != 0:
            return {"status": "fail", "errors": result.error, "score": 0.0}
        return {"status": "pass", "score": 1.0}
    except TimeoutError:
        return {"status": "fail", "errors": ["Execution timed out"], "score": 0.0}
```

**Citations:** The *planner-generator-evaluator* pattern is recognized for improving output quality. Looping on feedback until meeting a score is common in code generation and writing tasks.

## Study Mentor Agent

**Purpose:** Assist with learning and exam preparation. Given a subject and deadline, it generates study plans, quizzes, and resources tailored to the student’s learning style.

**Responsibilities:** 
- **Curriculum Planning:** Break down a subject into topics/chapters and schedule study sessions.
- **Quiz/Flashcard Generation:** Create practice questions or summaries on demand.
- **Resource Recommendation:** Suggest readings, videos (via YouTube Agent), or exercises.
- **Progress Tracking:** Update Memory with milestones (chapters completed).

**Interface:** 
- **Input:** e.g. `{ "agent": "StudyMentor", "action": "CreateStudyPlan", "parameters": {"subject": "Algorithms", "weeks": 2} }`.
- **Output:** Structured plan, e.g. 
  ```json
  {"plan": [
      {"day":1, "topics": ["Sorting", "Big-O"]},
      {"day":2, "topics": ["Binary Search", "Graphs"]},
      ...
   ]}
  ```

**Internal Logic:** 
- Uses a mix of LLM planning and curated content. Likely a prompt/template like “As an expert tutor, generate a 7-day study schedule for subject X” (using GPT-4).
- Can incorporate memory (user prefers visual learning, so include videos). 
- Possibly fetches syllabus or a list of topics from an internal knowledge base (resource).

**Persistence:** 
- Writes the generated plan to Memory Agent under a key like “current_plan”.
- Marks progress as user confirms completion (via Task Agent).

**Error Handling:** 
- If LLM returns incomplete plan, fallback to default templates.
- Validate dates/times: ensure no conflicts (with Calendar Agent).

**Failure Modes:** 
- Plan too ambitious (overlaps tasks) – needs detection.
- LLM hallucinating incorrect topics – mitigated by templating with known topic list.

**Security:** 
- Limited risk. Mainly ensure no personal data leaked. 
- Prompts sanitized to avoid injection (via Security Agent).

**Permissions:** 
- Only requires reading subject and deadline. No external API needed (beyond YouTube and maybe search for resources via Research Agent, which has its own tools).

**Observability:** 
- Logs number of plans generated.
- Success if plan is accepted by user (tracked via evaluation or user feedback).

**Tests:** 
- Given a sample subject, verify it lists common topics (use a fixed syllabus to check).
- Edge: Zero weeks (return error), negative input.

**Sample Prompt Template:** 
```
You are a study planner. The user needs to study {subject} in {weeks} weeks. Generate a day-by-day plan listing topics to cover.
```
(Standard templating with Jinja-like placeholders.)

**Citations:** Educational planning agents combine pedagogical rules with LLM creativity (IBM calls them “lesson plan generators” for tutoring). (No direct cite, but structure follows RL tutor design.)

## Assignment Copilot Agent

**Purpose:** Assist with assignments and projects by understanding PDF/requirements and breaking them into tasks. Handles document upload as input.

**Responsibilities:** 
- **Document Ingestion:** Accept assignment PDFs or text and parse requirements.
- **Task Breakdown:** Decompose assignment into steps, estimate effort.
- **Solution Skeleton:** Provide hints or partial solutions, without full cheating.
- **Resource Lookup:** Use Research/YouTube agents to find relevant examples.

**Interface:** 
- **Input:** `{ "agent": "AssignmentCopilot", "action": "AnalyzeDocument", "parameters": {"file_url": "https://.../assignment.pdf"} }`.
- **Output:** JSON with sections:
  ```json
  {"tasks": [
      {"id":1, "description":"Understand problem statement"},
      {"id":2, "description":"Identify algorithm needed"},
      {"id":3, "description":"Write code for algorithm", "estimated_hours": 3}
   ]}
  ```

**Internal Flow:** 
- OCR or text extraction from PDF (using tools like Tesseract).
- NLP summarization: prompt an LLM with the text “List the subtasks required to complete this assignment”.
- Possibly use a specialized skill (PDF reader tool via MCP server).

**Persistence:** 
- Stores parsed tasks in Memory, linked to this assignment.
- Retains URL or name of assignment.

**Error Handling:** 
- If PDF text is unclear (OCR fails), return error to user to provide plaintext.
- If content too long, summarize in chunks.

**Failure Modes:** 
- Misunderstanding instructions (LLM hallucination).
- Incomplete parsing missing sections.

**Security:** 
- Validate uploaded files (no executables).
- Only parse content, do not execute any embedded macros.
- Mark content as *user data* and not share with other sessions.

**Permissions:** 
- Uses Filesystem MCP to read file; ensure path traversal is disallowed.
- No special user scopes needed beyond file access granted at upload time.

**Observability:** 
- Count of assignments processed.
- Time taken to analyze.
- Track errors due to bad input.

**Tests:** 
- Provide a known assignment PDF and compare output to expected steps.
- Try an empty or malicious file to ensure proper handling.

**Example (Pseudo):**

```python
text = pdf_tool.extract_text(file_url)
summary = llm.call("List steps: " + text)
return {"tasks": parse_json(summary)}
```

## Research Agent

**Purpose:** Fetch background information, definitions, and up-to-date content on requested topics. Acts as an internal search consultant, using web or databases to answer factual queries.

**Responsibilities:** 
- **Web Search:** Query search APIs for answers (e.g. via Bing API or Google Search API).
- **Summarization:** Combine search results and summarize key points in a helpful answer.
- **Citation:** Return references (titles/URLs) where applicable.
- **Integration with Memory:** Record interesting findings in Memory (if relevant to goals).

**Interface:** 
- **Input:** `{ "agent": "Research", "action": "QueryWeb", "parameters": {"query": "What is Dijkstra's algorithm?"} }`.
- **Output:** e.g. 
  ```json
  {"answer": "Dijkstra's algorithm finds shortest paths in a graph. It iteratively...", 
   "references": ["https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm"]}
  ```

**Internal Mechanics:** 
- Calls a search API (MCP tool for web search).
- Passes results to LLM with prompt like “Summarize these sources”.
- May use multiple LLM tools to cross-verify facts.

**Persistence:** 
- Does not store search queries; may cache frequently asked answers to avoid API overuse.

**Error Handling:** 
- If query fails (no internet), returns known static answer or apologizes.
- If no results, suggests refining query.

**Failure Modes:** 
- Outdated info on web (should check date).
- Hallucination in summarization (to mitigate, include sources in prompt and require quote).

**Security:** 
- Use safe browsing API to filter malicious sites.
- Sanitize query inputs to prevent injection to search engine (though usually safe).
- Limit rate of searches per user (API rate limiting).

**Permissions:** 
- Needs API key (stored securely).
- Only allowed to query publicly accessible info (no login needed).

**Observability:** 
- Log queries and latencies.
- Monitor unsuccessful queries to improve prompts.

**Performance:** 
- Response may take 1-2 seconds due to external API; not critical but should be reasonable.
- Use caching (e.g. Redis) for repeated queries.

**Tests:** 
- Known question -> expected summary.
- Query nonsense -> empty references, fallback answer.

## YouTube Learning Agent

**Purpose:** Find educational videos on YouTube relevant to a topic (e.g. algorithm lectures, tutorials). Complements Research Agent with multimedia.

**Responsibilities:** 
- **Search YouTube:** Use YouTube Data API (MCP) to search for videos given keywords.
- **Filter:** Select based on relevance, length (<1 hour), publish date, and license.
- **Summarize / Present:** Return video titles and links in structured format.

**Interface:** 
- **Input:** `{ "agent": "YouTubeAgent", "action": "SearchVideos", "parameters": {"query": "quick sort algorithm lecture"} }`.
- **Output:** 
  ```json
  {"videos": [
     {"title": "QuickSort Explained", "url": "https://youtu.be/XYZ", "duration": "15m"},
     {"title": "Quick Sort Tutorial", "url": "https://youtu.be/ABC", "duration": "20m"}
  ]}
  ```

**Internal Flow:** 
- Calls YouTube Data API (requires API key).
- Parses results (filter by quality).
- Possibly reads video description with LLM to ensure match.

**Error Handling:** 
- If no results, respond with a polite note.
- If API limit reached, skip and log error.

**Security:** 
- Only fetch data via official API (mitigate scraping).
- Ensure returned links are not malicious.

**Permissions:** 
- Requires YouTube Data API key with read-only scope.

**Observability:** 
- Count of video searches.
- Clickthrough or usage feedback (could integrate if user marks useful).

**Tests:** 
- Known query -> check correct video list structure.
- Malicious query (script) -> ensure no injection.

## Task Agent

**Purpose:** Manage to-do items and deadlines. It creates, updates, and monitors tasks (both user-generated and agent-generated).

**Responsibilities:** 
- **Create Task:** From Gmail (due dates) or user input (“remind me to study”).
- **Track Progress:** Mark tasks as complete, remind if overdue.
- **Sync with Memory:** Record tasks and completions for future suggestions.
- **Interact with Calendar:** Potentially create Calendar events for tasks with dates (coordinate with Calendar Agent).

**Interface:** 
- **Input:** e.g. `{ "agent": "Task", "action": "CreateTask", "parameters": {"title": "Submit DSA assignment", "due": "2026-06-25"} }`.
- **Output:** 
  ```json
  {"task_id": "t123", "status": "pending"}
  ```

**Internal:** 
- Uses an internal DB or bug-tracker style store for tasks.
- Generates reminders: e.g. if due is near and not done, notify user (could push via VAHI UI).

**Persistence:** 
- Persist tasks in DB, linked to user.
- Syncs major ones with Calendar Agent if needed (deconflict scheduling).

**Error Handling:** 
- If past due date specified, correct to “today” or reject.
- If conflicting task IDs, generate unique.

**Failure Modes:** 
- Clock errors (time zones).
- Duplicate tasks (could merge).

**Security:** 
- Tasks are user-specific; ensure isolation. No one else can list your tasks.

**Permissions:** 
- Standard (no external APIs except optionally Calendar).

**Observability:** 
- Task completion rate (how many tasks done).
- Average lead time (days before due tasks are created).

**Tests:** 
- Create, update, delete tasks; verify state in DB.
- Edge: invalid date format.

## Coding Agent

**Purpose:** Generate code solutions and assist in programming tasks across languages (e.g. Python, Java). Complements human coder by producing snippets, debug hints, etc.

**Responsibilities:** 
- **Code Generation:** Based on user request or assignment context, produce code (functions, classes).
- **Code Explanation:** Explain code snippets when asked.
- **Refactoring:** Optimize or reformat given code.
- **Language Support:** Handle major languages (Python, Java, C++, etc.) via parametrized prompts.

**Interface:** 
- **Input:** e.g. `{ "agent": "Coding", "action": "GenerateCode", "parameters": {"language":"python", "requirement": "function to compute gcd of two numbers"} }`.
- **Output:** 
  ```json
  {"code": "def gcd(a,b): ...", "language": "python"}
  ```

**Internal:** 
- Uses LLM (GPT-4o or ChatGPT) with system prompts specialized per language (similar to Copilot).
- May incorporate Code-AI models (Codex-like) if available.
- Pre/post-process: e.g. wrap answer in markdown code blocks if needed.

**Persistence:** 
- Does not store code beyond response, unless user saves (Memory may record “last solution”).

**Error Handling:** 
- If no valid code, say so or ask for clarification.
- If asked to do insecure operations (e.g. run shell), politely decline (via Security).

**Failure Modes:** 
- Hallucinated code (LLM inventing nonexistent functions).
- Syntax errors (caught by Evaluation Agent).

**Security:** 
- Disallow generation of harmful code (e.g. malware).
- Do not include secrets in code (sanitize outputs).

**Permissions:** 
- None special, code is produced locally.

**Observability:** 
- Logs languages used.
- Time per generation.
- Track if generated code fails Evaluation (feedback loop to refine prompts).

**Tests:** 
- Request small functions, verify correctness via unit tests.
- Ask for known algorithms (factorial, sort).
- Edge: very large codebase request (should fail gracefully).

## Code Review Agent

**Purpose:** Analyze user-provided code for errors, style issues, and possible improvements.

**Responsibilities:** 
- **Static Analysis:** Run linters or style checkers.
- **Bug Detection:** Identify logical errors or security issues.
- **Refactoring Suggestions:** Offer performance or readability enhancements.
- **Explain Findings:** Summarize issues and suggested fixes.

**Interface:** 
- **Input:** `{ "agent": "CodeReview", "action": "ReviewCode", "parameters": {"language": "python", "code": "<string>"} }`.
- **Output:** 
  ```json
  {"issues": [
     {"line": 3, "type": "bug", "message": "Index out of range possible"},
     {"line": 10, "type": "style", "message": "PEP8 naming convention"}
   ]}
  ```

**Internal:** 
- Integrates tools (e.g. pylint, flake8) and LLM to parse results.
- Could use GPT with a prompt “Review this code and list issues”.

**Error Handling:** 
- If code too large, ask user to limit scope.
- If unsupported language, return error.

**Security:** 
- Runs code analysis only, not execution. Safe as static analysis.
- Still sandbox in case of malicious code (some linters can execute code).

**Observability:** 
- Number of issues found.
- Frequency by type (bug vs style).
- Improvement rate after fix (if tracked).

**Tests:** 
- Feed code with known issues, check detection.
- Good code (expect empty issues).

## Debug Agent

**Purpose:** Diagnose runtime errors from compiled/executed code. Works with Evaluation Agent.

**Responsibilities:** 
- **Error Explanation:** Given an exception or stack trace, suggest fixes.
- **Interactive Debugging:** If code fails on test, suggest changes.
- **Log Analysis:** For production code, analyze logs to find root cause.
  
**Interface:** 
- **Input:** `{ "agent": "Debug", "action": "ExplainError", "parameters": {"error": "IndexError: list index out of range on line 5", "code": "<string>"} }`.
- **Output:** 
  ```json
  {"explanation": "This error occurs when you access a list index that doesn't exist. In line 5, ensure the list has enough elements or check bounds."}
  ```

**Internal:** 
- Uses LLM with prompt “Explain this Python error”.
- May cross-reference known error docs (StackOverflow).
- Possibly executes minimal example to reproduce.

**Security:** 
- Error messages are user data; no special risk.

**Tests:** 
- Provide typical errors (division by zero, null pointer) and verify explanation accuracy.
- Non-error code -> expect no explanation needed.

## Gmail MCP Server

**Purpose:** Expose Gmail features (read, send email) to VAHI via the standardized MCP (Model Context Protocol). Allows agents to interact with user’s inbox through secure API.

**Key Primitives:** As an MCP server, it provides *Prompts*, *Resources*, and *Tools* related to Gmail.
- **Prompts:** (Optional) canned query prompts (not critical for Gmail).
- **Resources:** For example, `Resource: LabelList` (list of Gmail labels), `Resource: InboxCount`.
- **Tools:** Action APIs:
  - `ListMessages` (query inbox, parameters: label, max_results).
  - `GetMessage` (fetch email content, param: message_id).
  - `SendMessage` (send email, params: to, subject, body).
  - `ListLabels`, `CreateDraft`, `DeleteMessage`, etc.

**Endpoints:** 
- Typically runs as local process with JSON-RPC over stdio or HTTP. Endpoint URLs (for VAHI internal use) might be like `http://localhost:PORT/mcp/Gmail`.

**Authentication (OAuth 2.0):** 
- Uses Google OAuth flow with scopes limited to Gmail. Important scopes include:
  - `gmail.readonly` (read messages),
  - `gmail.send` (send emails).
  - Use the **least privileged** scopes: prefer `gmail.send` over `mail.google.com`.
- The VAHI frontend obtains user consent to access Gmail data through Google’s OAuth (ensure app verification if using sensitive scopes).
- Store refresh tokens securely (Vault).

**Rate Limits:** 
- Google Gmail API has quotas (e.g. 250 limit per user per sec for read, etc. from Google docs). VAHI should cache results and batch requests to avoid hitting limits.

**Input Validation:** 
- Sanitize email content (no HTML injection).
- Enforce body size limits.

**Sandboxing:** 
- The server runs as a separate service, likely on a dedicated container. 
- Access only the Gmail API (no file system or other network allowed).

**Security:** 
- Ensure SSL/TLS to Google (API uses HTTPS).
- Store credentials securely (ENV variables or secrets manager).
- Confirmation: sending mail always requires user approval (human-in-loop).

**MCP Considerations:** 
- Follow Anthropic’s MCP spec for Gmail, with proper JSON-RPC structure.
- The server registers its capabilities (methods for list/send) so VAHI knows what tools are available.

**Failure Modes:** 
- Expired OAuth token (auto-refresh).
- API errors (e.g. Gmail unavailable) – propagate error to agent.

## Calendar MCP Server

**Purpose:** Allow VAHI agents to view and create calendar events via Google Calendar API.

**Tools:** 
- `ListEvents(dateRange, calendarId)`, `CreateEvent(eventData)` (with details like time, attendees).
- `GetCalendars`, `DeleteEvent`, etc.

**Endpoints:** 
- JSON-RPC interface, e.g. `http://localhost:PORT/mcp/Calendar`.

**Auth:** 
- OAuth scopes such as:
  - `calendar.events` (view/edit events),
  - `calendar.readonly` (view only).
- Configure OAuth consent for these scopes.

**Rate Limits:** 
- Google calendar has quotas (e.g. 250 requests per user per second).
- Use calendar batching API for efficiency if creating many events.

**Validation:** 
- Ensure event times are in ISO format.
- Prevent creating overlapping events (calendar conflict checks).

**Sandbox:** 
- Similar sandbox as Gmail MCP.

**Security:** 
- TLS to Google.
- Confirm event creation with user as needed.

## GitHub MCP Server

**Purpose:** Integrate with GitHub to read repo files, issues, or commit code.

**Tools:** 
- `ListRepos(user)`, `GetRepoContents(repo, path)`, `CreateIssue`, `CommitFile`.
- GitHub has separate APIs for OAuth apps and GitHub Apps. Use OAuth app for simplicity.

**Endpoints:** 
- `http://localhost:PORT/mcp/GitHub`.

**Auth:** 
- OAuth scopes (GitHub uses coarse scopes):
  - Use `public_repo` for public repos only, or `repo` for full access.
  - Prefer `public_repo` if possible.
- Use standard GitHub OAuth flow; store access token.

**Rate Limits:** 
- GitHub API v3: 5000 requests per hour per authenticated user.
- Implement caching and conditional requests (ETags).

**Validation:** 
- Validate repo names (prevent injection).
- For `CommitFile`, ensure branch and path are authorized.

**Sandbox:** 
- Calls to GitHub from MCP server are outbound; no external input executed locally.

**Security:** 
- Store OAuth token securely.
- Least privilege: do not request `repo` if only read is needed.

## Filesystem MCP Server

**Purpose:** Provide agents a way to read/write user files via a standardized MCP interface.

**Tools:** 
- `ListDirectory(path)`, `ReadFile(path)`, `WriteFile(path, contents)`, `UploadFile(url)`.

**Design:** 
- Expose a restricted sandboxed view of a project directory (e.g. student’s workspace).
- Paths validated to prevent escaping the root directory.

**Auth:** 
- Could be simple (internal use only) or use user’s login (if multi-user). For Kaggle, likely single user, so token if any.

**Rate Limits:** 
- None, but guard against massive reads/writes.

**Validation:** 
- Allow only certain file types (e.g. `.py`, `.md`). Block executables.
- Validate JSON schema for write requests.

**Sandbox:** 
- Runs in container with volume mount. File ops only within pre-configured folder.

**Security:** 
- As local MCP, should not run arbitrary code; treat uploaded content carefully.

## SECURITY.md (Summary)

**Threat Model:** VAHI operates on personal data (emails, tasks, learning history). Threats include:
- **Prompt Injection:** Malicious user input that attempts to alter agent behavior or leak internal prompts. 
- **Unauthorized Actions:** Agents or tools executing beyond allowed scope (sending emails, modifying repos).
- **Data Leakage:** Sensitive information exposed in logs or memory.
- **Compromised Tools:** External API compromise (e.g. Gmail token stolen).
- **Agent Impersonation:** Fake agent-to-agent messages.

**Defenses:** 
- **Input Validation:** All messages are sanitized. The Security Agent never trusts inputs without checks.
- **Permission Checks:** Enforce *least privilege* – e.g. only allow GmailAgent to send email after explicit user confirmation.
- **Prompt Hierarchy:** System and security prompts cannot be overridden by user content (instruction isolation).
- **Monitoring & Alerting:** Behavioral analytics detect unusual agent sequences or data spikes.
- **Human-in-Loop:** Critical actions (email sends, repo writes) always require explicit user OK.
- **Audit Logging:** All decisions logged (as JSON audit entries) for forensic analysis.
- **Secrets Management:** Tokens/keys stored only in secure vault/environment, never in code or memory.

**Incident Response:** 
- Isolate compromised components, rotate secrets, analyze logs.
- We follow guidelines like isolating affected agents and forensic logging.

(Refer to **SECURITY.md** for full details.)

## MODEL_HARNESS.md (Summary)

**Model Selection:** VAHI leverages state-of-the-art LLMs for reasoning: e.g. GPT-4o (multimodal, reasoning). For STT we use **OpenAI Whisper** (open-source, ~95% accuracy) or Google Cloud STT as fallback.

**Prompt Templates:** Standardized prompt engineering per agent. For example:
- Orchestrator uses a decomposition template (e.g. “You are an orchestrator agent...”) referencing MindStudio’s orchestrator pattern.
- Security Agent uses strict instruction templates to filter injection attempts.

**Evaluation Metrics:** 
- **Accuracy:** Compare agent outputs to ground truth (when available). E.g., assignment tasks vs rubric.
- **Hallucination Rate:** Measure fraction of outputs that are objectively incorrect. We track this via test queries (e.g. factual Q&A).
- **Latency:** Measure response times for each agent call (LLM inference, MCP calls).
- **Throughput:** For multi-user load, monitor QPS and scaling.
- **Error Rate:** Failures/timeouts percentage.

**Automated Test Harness:** 
- Synthetic datasets: E.g. sample exam questions with known answers for the Study Mentor; code problems for Coding/Debug; factual queries for Research.
- Unit tests: verify agent code logic (as above).
- End-to-end scenarios: scripted dialogues simulating a student workflow.

**A/B Testing Plan:** 
- Deploy variants of prompts (e.g. different wording for Study Mentor) and compare performance metrics (task completion, user satisfaction).
- Monitor key business metrics (e.g. user productivity tasks done) behind feature flags.

**Monitoring & Production:** 
- Instrument all agents to emit logs and metrics (e.g. via Prometheus/Grafana) for latency, error, throughput.
- Set up alerts on SLA breaches or spike in hallucinations.

**Rollout & Rollback:** 
- Canary deploy new model versions to a subset of sessions.
- Use health checks: if error rate or hallucinations exceed threshold, automatically rollback to previous stable model (following DevOps best practices).

(Refer to **MODEL_HARNESS.md** for full plan.)