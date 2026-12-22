from workflow.graph import engineering_graph


class Orchestrator:
    """Compatibility entry point for the LangGraph engineering workflow."""

    @staticmethod
    def run_pipeline(user_message: str, on_event=None) -> str:
        result = engineering_graph.invoke({
            "user_message": user_message,
            "on_event": on_event,
        }, config={"recursion_limit": 128})
        return result.get("final_reply", "Pipeline finished without a summary.")
