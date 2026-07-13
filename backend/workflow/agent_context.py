import sys
from tools.manager import ToolManager


class AgentContext:

    def __init__(self, user_message: str, on_event=None):
        self.user_message = user_message
        self.on_event = on_event
        self.history = []
        self.memory_context = ""
        self.modified_files = set()
        self.tool_manager = ToolManager()

        # Reconfigure standard output encoding to handle unicode safely
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
