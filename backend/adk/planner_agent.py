from backend.agents.planner import PlannerAgent

class ADKPlannerAgent:
    """
    ADK Wrapper for the PlannerAgent.
    """
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.planner = PlannerAgent(session_id)
        self.name = "ADKPlanner"
        
    def plan(self, query: str, context: dict = None) -> dict:
        return self.planner.create_plan(query, context)
