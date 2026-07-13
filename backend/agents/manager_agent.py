from workflow.orchestrator import Orchestrator


class ManagerAgent:

    @staticmethod
    def run(user_message: str, on_event=None) -> str:
        """
        Public entry point that orchestrates the entire agentic pipeline.
        """
        return Orchestrator.run_pipeline(user_message, on_event=on_event)
