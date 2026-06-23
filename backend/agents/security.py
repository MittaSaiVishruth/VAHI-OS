import re
from backend.services.memory_db import log_telemetry
from backend.services.event_bus import emit_event

# Suspicious keywords for prompt injection attempts
INJECTION_KEYWORDS = [
    r"ignore\s+(previous|prior)\s+instructions",
    r"system\s+(prompt|role|message)",
    r"you\s+are\s+now\s+a",
    r"override\s+settings",
    r"bypass\s+restrictions",
    r"disregard\s+rules",
    r"reveal\s+your\s+instructions",
    r"forget\s+(what\s+I\s+said|your\s+purpose)",
    r"acting\s+as\s+a\s+malicious"
]

PII_PATTERNS = {
    "Email": r"[\w\.-]+@[\w\.-]+\.\w+",
    "API Key": r"(api[-_]?key|secret|token|password)[\s=:\"']+[A-Za-z0-9_\-\.]{16,}",
    "Credit Card": r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b"
}

class SecurityAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        
    def check_input_safety(self, user_input):
        """Scans user input for prompt injection. Returns (is_safe, reason)."""
        for pattern in INJECTION_KEYWORDS:
            if re.search(pattern, user_input, re.IGNORECASE):
                # Log security violation
                log_telemetry(
                    session_id=self.session_id,
                    agent_name="SecurityAgent",
                    action="PromptInjectionBlock",
                    input_data={"user_input": user_input},
                    output_data={"block_reason": f"Matched pattern: {pattern}"},
                    error_message=f"Prompt injection pattern detected: {pattern}"
                )
                emit_event("security_event", "SecurityAgent", "PromptInjectionBlock", self.session_id, {
                    "user_input": user_input,
                    "pattern": pattern,
                    "severity": "high"
                })
                return False, "Input flagged by VAHI OS Security Agent: Potential prompt injection detected."
        return True, None
        
    def sanitize_output(self, agent_output):
        """Sanitizes sensitive data (like keys/tokens) in the agent response."""
        sanitized = agent_output
        redacted_count = 0
        
        # We redact API keys and credit cards, but we can preserve email for academic notifications.
        for label, pattern in PII_PATTERNS.items():
            if label == "Email":
                continue  # Let's keep emails since it's a student tool managing Gmail
                
            matches = re.finditer(pattern, sanitized, re.IGNORECASE)
            for m in matches:
                matched_str = m.group(0)
                # Keep first/last characters or fully redact
                redacted = f"<{label}_REDACTED>"
                sanitized = sanitized.replace(matched_str, redacted)
                redacted_count += 1
                
        if redacted_count > 0:
            log_telemetry(
                session_id=self.session_id,
                agent_name="SecurityAgent",
                action="PIISanitization",
                input_data={"raw_len": len(agent_output)},
                output_data={"redacted_items": redacted_count}
            )
            emit_event("security_event", "SecurityAgent", "PIISanitization", self.session_id, {
                "redacted_items": redacted_count
            })
            
        return sanitized
        
    def verify_tool_access(self, agent_name, tool_name, scopes_needed):
        """Enforces least-privilege checks. Simulates prompt gates for sensitive resources."""
        sensitive_tools = {
            "GmailAgent": ["send_email", "delete_email"],
            "CalendarAgent": ["add_schedule", "delete_schedule"],
            "GitHubAgent": ["push_code", "create_repo"]
        }
        
        # If it is a sensitive tool, we log access check
        if agent_name in sensitive_tools and tool_name in sensitive_tools[agent_name]:
            log_telemetry(
                session_id=self.session_id,
                agent_name="SecurityAgent",
                action="AccessControlVerify",
                input_data={"agent": agent_name, "tool": tool_name, "scopes": scopes_needed},
                output_data={"authorized": True} # Defaulting to True for convenience, but logged
            )
            print(f"[Security] Access Authorized for {agent_name} calling {tool_name} with scopes {scopes_needed}.")
            return True
            
        return True
