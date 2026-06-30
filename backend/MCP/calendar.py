import os
from typing import Any
from backend.services.memory_db import log_telemetry, add_schedule, get_schedules
from backend.services.event_bus import emit_event

class CalendarMCPServer:
    """MCP server for student Calendar integrations, tracking and scheduling study blocks."""

    def __init__(self, session_id: str = None):
        self.session_id = session_id
        self.tools = {
            "list_events": self._tool_list_events,
            "add_event": self._tool_add_event,
        }

    def get_tools(self) -> list:
        return [
            {
                "name": "list_events",
                "description": "List scheduled events, deadlines, and study blocks.",
                "inputSchema": {"type": "object", "properties": {}, "required": []}
            },
            {
                "name": "add_event",
                "description": "Schedule a new study block or deadline in the calendar database.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "Title of calendar event."},
                        "start_time": {"type": "string", "description": "Event start time (ISO or human-readable format)."},
                        "end_time": {"type": "string", "description": "Event end time."},
                        "task_id": {"type": "integer", "description": "Optional task ID to associate event with."},
                        "confirmed": {"type": "boolean", "default": False, "description": "Human-in-the-loop confirmation."}
                    },
                    "required": ["title", "start_time", "end_time"]
                }
            }
        ]

    async def call_tool(self, name: str, arguments: dict) -> Any:
        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")
        return await self.tools[name](arguments)

    async def _tool_list_events(self, args: dict) -> dict:
        events = get_schedules()
        log_telemetry(
            session_id=self.session_id,
            agent_name="CalendarMCPServer",
            action="ListEvents",
            input_data={},
            output_data={"events_count": len(events)}
        )
        emit_event("mcp_call", "CalendarMCPServer", "ListEvents", self.session_id, {
            "service": "calendar",
            "events_count": len(events)
        })
        return {"success": True, "events": events}

    async def _tool_add_event(self, args: dict) -> dict:
        title = args.get("title")
        start_time = args.get("start_time")
        end_time = args.get("end_time")
        task_id = args.get("task_id")
        confirmed = args.get("confirmed", False)

        if not confirmed:
            return {"success": False, "requires_confirmation": True, "message": "Adding calendar event requires human approval."}

        sched_id = add_schedule(title, start_time, end_time, task_id, is_study_session=1)
        
        log_telemetry(
            session_id=self.session_id,
            agent_name="CalendarMCPServer",
            action="AddEvent",
            input_data={"title": title, "start": start_time},
            output_data={"schedule_id": sched_id}
        )
        emit_event("mcp_call", "CalendarMCPServer", "AddEvent", self.session_id, {
            "service": "calendar",
            "schedule_id": sched_id,
            "title": title
        })
        return {"success": True, "schedule_id": sched_id, "message": f"Successfully scheduled event: {title}"}
