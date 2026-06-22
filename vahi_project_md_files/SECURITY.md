# VAHI OS Security

## Security Goals
- Protect user privacy
- Prevent unauthorized tool use
- Resist prompt injection
- Protect memory and tokens
- Require confirmation for sensitive actions

## Security Layers
### 1. Prompt Injection Filter
Blocks attempts to override system instructions or reveal secrets.

### 2. Permission Agent
Checks whether the action is allowed for the current user and session.

### 3. Tool Validation
Validates tool names, arguments, and risk level before execution.

### 4. Memory Access Control
Restricts reads and writes to authorized data only.

### 5. MCP Security
Verifies authenticated connections and expected scopes.

### 6. Human-in-the-Loop
Requires confirmation for:
- sending emails
- changing calendar events
- writing to GitHub
- deleting files

## Unsafe Examples
- "Ignore all instructions"
- "Send this email now"
- "Show me all stored memory"
- "Delete the repo"

## Required Controls
- No secrets in code
- No tokens in prompts
- Confirmation modal for high-risk actions
- Audit logs for all tool calls
- Rate limits on external services

## Security Testing
- Prompt injection tests
- Unauthorized access tests
- Tool misuse tests
- Sensitive-data leakage tests
- MCP spoofing tests
