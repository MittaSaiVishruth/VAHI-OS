import os
import json
from typing import Any
from backend.services.memory_db import log_telemetry
from backend.services.event_bus import emit_event

class GmailMCPServer:
    """MCP server for Gmail integrations, checking emails, and sending drafts/reminders."""

    def __init__(self, session_id: str = None):
        self.session_id = session_id
        self.tools = {
            "check_emails": self._tool_check_emails,
            "send_email": self._tool_send_email,
        }

    def get_tools(self) -> list:
        return [
            {
                "name": "check_emails",
                "description": "Scan inbox for academic updates, homework notifications, and assignment due dates.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "default": "assignment", "description": "Subject search terms."}
                    },
                    "required": []
                }
            },
            {
                "name": "send_email",
                "description": "Send a notification or update email to a professor, peer, or self.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "to": {"type": "string", "description": "Recipient email address."},
                        "subject": {"type": "string", "description": "Email subject line."},
                        "body": {"type": "string", "description": "Email body content."},
                        "confirmed": {"type": "boolean", "default": False, "description": "Human-in-the-loop confirmation."}
                    },
                    "required": ["to", "subject", "body"]
                }
            }
        ]

    async def call_tool(self, name: str, arguments: dict) -> Any:
        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")
        return await self.tools[name](arguments)

    async def _tool_check_emails(self, args: dict) -> dict:
        query = args.get("query", "assignment").lower()
        
        # Curious mock details that match student context
        mock_emails = [
            {
                "id": "msg_001",
                "from": "prof.smith@university.edu",
                "subject": "STATS 201 - Midterm Assignment Published",
                "date": "2026-06-25",
                "body": "Hi Class, the statistics assignment on Probability Distributions is now available. It is due next Monday 2026-06-28. Estimated completion time is 3 hours. Good luck!"
            },
            {
                "id": "msg_002",
                "from": "ta.jake@university.edu",
                "subject": "CS 301 - Lab Project 3 Extension",
                "date": "2026-06-28",
                "body": "The Binary Search Tree lab project deadline is extended to Friday at 11:59 PM. Please make sure your sandbox test cases compile."
            }
        ]

        filtered = [e for e in mock_emails if query in e["subject"].lower() or query in e["body"].lower()]
        
        log_telemetry(
            session_id=self.session_id,
            agent_name="GmailMCPServer",
            action="CheckEmails",
            input_data={"query": query},
            output_data={"emails_found": len(filtered)}
        )
        emit_event("mcp_call", "GmailMCPServer", "CheckEmails", self.session_id, {
            "service": "gmail",
            "query": query,
            "emails_found": len(filtered)
        })
        return {"success": True, "emails": filtered}

    async def _tool_send_email(self, args: dict) -> dict:
        to = args.get("to")
        subject = args.get("subject")
        body = args.get("body")
        confirmed = args.get("confirmed", False)

        if not confirmed:
            return {"success": False, "requires_confirmation": True, "message": "Email send requires human approval."}

        log_telemetry(
            session_id=self.session_id,
            agent_name="GmailMCPServer",
            action="SendEmail",
            input_data={"to": to, "subject": subject},
            output_data={"status": "sent"}
        )
        emit_event("mcp_call", "GmailMCPServer", "SendEmail", self.session_id, {
            "service": "gmail",
            "to": to,
            "subject": subject
        })
        return {"success": True, "message": f"Email successfully sent to {to}."}
