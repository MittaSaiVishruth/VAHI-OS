from typing import Any
from pydantic import ConfigDict
from google.adk.agents import LlmAgent
from backend.agents.orchestrator import OrchestratorAgent


class ADKRootAgent(LlmAgent):
    model_config = ConfigDict(arbitrary_types_allowed=True, extra="allow")
    """ADK-backed root agent that preserves the existing orchestrator workflow."""

    def __init__(self, session_id: str):
        super().__init__(
            name="RootOrchestrator",
            description="Routes user requests through VAHI OS orchestration and existing platform services.",
            instruction=(
                "You are the VAHI OS root agent. Route user requests using the existing orchestrator "
                "workflow and provide a concise summary of the result."
            ),
            model="gemini-2.5-flash",
        )
        object.__setattr__(self, "session_id", session_id)
        object.__setattr__(self, "orchestrator", OrchestratorAgent(session_id))

    def process(self, query: str) -> dict:
        """Process the query by delegating to the internal orchestrator."""
        orchestrator = getattr(self, "orchestrator", None)
        if orchestrator is None:
            orchestrator = OrchestratorAgent(self.session_id)
            object.__setattr__(self, "orchestrator", orchestrator)
        return orchestrator.process_request(query)

    async def run(self, query: str, **kwargs: Any) -> Any:
        return self.process(query)
