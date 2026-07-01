from backend.adk.root_agent import ADKRootAgent
from backend.services.memory_db import log_telemetry

class ADKRunner:
    """
    Standard ADK Runner to execute the root agent graph.
    """
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.root_agent = ADKRootAgent(session_id)
        
    def run(self, query: str) -> dict:
        log_telemetry(
            session_id=self.session_id,
            agent_name="ADKRunner",
            action="RunGraph",
            input_data={"query": query},
            output_data={"status": "delegating_to_root"}
        )
        return self.root_agent.process(query)
