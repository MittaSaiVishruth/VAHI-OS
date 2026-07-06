from pydantic import ConfigDict
from google.adk.agents import LlmAgent
from backend.agents.planner import PlannerAgent


class ADKPlannerAgent(LlmAgent):
    model_config = ConfigDict(arbitrary_types_allowed=True, extra="allow")
    """ADK-backed planner agent wrapping the existing planner implementation."""

    def __init__(self, session_id: str):
        super().__init__(
            name="ADKPlanner",
            description="Creates structured study plans and schedules for the student.",
            instruction="Create a concise study plan from the user's request.",
            model="gemini-2.5-flash",
        )
        object.__setattr__(self, "session_id", session_id)
        object.__setattr__(self, "planner", PlannerAgent(session_id))

    def plan(self, query: str, context: dict = None) -> dict:
        return self.planner.generate_plan(query, context)
