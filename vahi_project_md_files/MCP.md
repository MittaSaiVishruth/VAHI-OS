# VAHI OS MCP Integrations

## Purpose
MCP servers extend VAHI with external capabilities without bloating the core model prompt.

## Recommended MCPs
### Gmail MCP
Use for inbox reading, summarization, and draft creation.

### Calendar MCP
Use for event creation, reminders, and schedule updates.

### GitHub MCP
Use for repository inspection, commits, issues, and progress reporting.

### Filesystem MCP
Use for reading local project files, notes, PDFs, and documents.

### Browser/Search MCP
Use for web research and resource discovery.

## Permission Model
- Read-only access by default
- Draft-only actions require approval
- Write actions require explicit confirmation
- No hidden scopes
- No broad access tokens in prompts

## Example Flow
1. User asks VAHI to summarize assignments.
2. Gmail Agent queries Gmail MCP.
3. Task Agent extracts deadlines.
4. Calendar Agent schedules study time.
5. Memory Agent stores the result.

## Implementation Notes
- Use OAuth where possible.
- Store secrets in environment variables or secret manager.
- Validate every MCP response before passing it to another agent.
- Log tool calls for observability.
