from pydantic import ConfigDict
from google.adk.agents import LlmAgent
from backend.agents.memory_agent import MemoryAgent


class ADKMemoryAgent(LlmAgent):
    model_config = ConfigDict(arbitrary_types_allowed=True, extra="allow")
    """ADK-backed memory agent wrapping the existing memory implementation."""

    def __init__(self, session_id: str):
        super().__init__(
            name="ADKMemory",
            description="Maintains and retrieves the student's persistent memory and profile context.",
            instruction="Retrieve and update the student's context based on the conversation.",
            model="gemini-2.5-flash",
        )
        object.__setattr__(self, "session_id", session_id)
        object.__setattr__(self, "memory", MemoryAgent(session_id))

    def recall(self, query: str) -> str:
        return self.memory.get_context_for_llm()

    def memorize(self, info: str):
        self.memory.extract_and_store_facts(info, "")
