import sys


class AgentContext:

    def __init__(self, user_message: str, on_event=None):
        self.user_message = user_message
        self.on_event = on_event
        self.history = []
        self.memory_context = ""
        self.modified_files = set()

        # Set when a tool execution fails and the LangGraph routes debugging.
        self.execution_failed: bool = False
        self.code_changed: bool = False

        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
