from backend.agents.orchestrator import OrchestratorAgent

class ADKRootAgent:
    """
    ADK Wrapper for the OrchestratorAgent.
    Acts as the primary entry point for user intents.
    """
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.orchestrator = OrchestratorAgent(session_id)
        self.name = "RootOrchestrator"
        
    def process(self, query: str) -> dict:
        """Process the query by delegating to the internal orchestrator."""
        return self.orchestrator.process_request(query)
