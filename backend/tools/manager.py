from tools.registry import TOOLS


# Map of tools whose LLM responses sometimes emit `arguments` as a bare string
# instead of a dict — map it to the correct parameter name automatically.
_SINGLE_STRING_PARAM: dict[str, str] = {
    "run_pip":     "arguments",
    "run_npm":     "arguments",
    "run_git":     "arguments",
    "run_command": "command",
    "run_python":  "script_path",
}


class ToolManager:

    def execute(self, tool_name: str, arguments):
        tool = TOOLS.get(tool_name)

        if tool is None:
            return {
                "success": False,
                "error": f"Unknown tool '{tool_name}'"
            }

        # ── Normalize arguments ────────────────────────────────────────────
        # The LLM sometimes emits `arguments` as a plain string rather than
        # a dict (e.g. {"tool": "run_pip", "arguments": "install requests"}).
        # Detect this and wrap it into the expected keyword-argument dict.
        if isinstance(arguments, str):
            param_name = _SINGLE_STRING_PARAM.get(tool_name, "arguments")
            arguments = {param_name: arguments}

        # Guard against any other non-dict type
        if not isinstance(arguments, dict):
            return {
                "success": False,
                "error": (
                    f"Tool '{tool_name}' received arguments of type "
                    f"'{type(arguments).__name__}' — expected a dict."
                )
            }

        return tool.execute(**arguments)