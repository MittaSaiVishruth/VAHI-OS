from backend.agents.memory import MemoryAgent

class ADKMemoryAgent:
    """
    ADK Wrapper for the MemoryAgent.
    """
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.memory = MemoryAgent(session_id)
        self.name = "ADKMemory"
        
    def recall(self, query: str) -> str:
        return self.memory.retrieve_context(query)
        
    def memorize(self, info: str):
        self.memory.extract_and_store_facts(info)
