from backend.adk.root_agent import ADKRootAgent
from backend.adk.planner_agent import ADKPlannerAgent
from backend.adk.memory_agent import ADKMemoryAgent
from backend.services.memory_db import log_telemetry


class ADKRunner:
    """Standard ADK Runner to execute the root agent graph."""

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.root_agent = ADKRootAgent(session_id)
        self.planner_agent = ADKPlannerAgent(session_id)
        self.memory_agent = ADKMemoryAgent(session_id)
        self.agent_graph = [
            ("RootOrchestrator", self.root_agent),
            ("ADKPlanner", self.planner_agent),
            ("ADKMemory", self.memory_agent),
        ]

    def run(self, query: str) -> dict:
        log_telemetry(
            session_id=self.session_id,
            agent_name="ADKRunner",
            action="RunGraph",
            input_data={"query": query},
            output_data={"status": "delegating_to_root", "graph": [name for name, _ in self.agent_graph]}
        )
        result = self.root_agent.process(query)
        result.setdefault("adk_graph", [name for name, _ in self.agent_graph])
        return result
