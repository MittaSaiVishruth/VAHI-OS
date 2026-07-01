from typing import Dict, Any
from backend.agents.security import SecurityAgent
from backend.services.memory_db import log_telemetry

class MCPGateway:
    """Unified MCP gateway for all registered MCP servers."""

    def __init__(self, servers: Dict[str, Any], session_id: str = None):
        self.session_id = session_id
        self.servers = servers
        self.security = SecurityAgent(session_id)
        self.tool_registry = self._build_registry()

    def _build_registry(self) -> Dict[str, Dict[str, Any]]:
        registry = {}
        for server_name, server in self.servers.items():
            for tool in server.get_tools():
                tool_name = tool["name"]
                registry[tool_name] = {
                    "server_name": server_name,
                    "tool": tool,
                    "server": server,
                }
        return registry

    def list_tools(self) -> list:
        return [tool_info["tool"] for tool_info in self.tool_registry.values()]

    async def call_tool(self, tool_name: str, arguments: dict) -> dict:
        if tool_name not in self.tool_registry:
            raise ValueError(f"Unknown MCP tool: {tool_name}")

        tool_info = self.tool_registry[tool_name]
        server_name = tool_info["server_name"]

        # Protect sensitive tools with confirmation semantics
        sensitive_actions = {
            "delete_file": "File deletion is sensitive and requires explicit confirmation.",
            "write_file": "File write is sensitive and requires explicit confirmation.",
            "commit_code": "GitHub code commits are sensitive and require explicit confirmation.",
            "add_event": "Calendar events are sensitive and require explicit confirmation.",
            "send_email": "Email sending is sensitive and requires explicit confirmation.",
            "delete_document": "Deleting local knowledge is sensitive and requires explicit confirmation.",
        }

        if tool_name in sensitive_actions and not arguments.get("confirmed", False):
            return {
                "success": False,
                "requires_confirmation": True,
                "message": sensitive_actions[tool_name],
                "tool_name": tool_name,
                "server": server_name
            }

        # Enforce a central permission check for MCP tools
        is_authorized = self.security.verify_tool_access(server_name, tool_name, scopes_needed=list(arguments.keys()), confirmed=arguments.get("confirmed", False))

        if tool_name in sensitive_actions and not is_authorized:
            return {
                "success": False,
                "requires_confirmation": True,
                "message": sensitive_actions[tool_name],
                "tool_name": tool_name,
                "server": server_name
            }

        result = await tool_info["server"].call_tool(tool_name, arguments)

        log_telemetry(
            session_id=self.session_id,
            agent_name="MCPGateway",
            action="CallTool",
            input_data={"tool_name": tool_name, "server_name": server_name, "arguments": arguments},
            output_data={"result_type": type(result).__name__}
        )
        return {
            "server": server_name,
            "tool_name": tool_name,
            "result": result,
        }
