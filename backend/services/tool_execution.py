"""Shared execution entry point used by the debugger and the MCP server."""

from tools.registry import TOOLS


def execute_registered_tool(tool_name: str, arguments: dict) -> dict:
    """Invoke a registered workspace operation with validated top-level input."""
    tool = TOOLS.get(tool_name)
    if tool is None:
        return {"success": False, "error": f"Unknown tool '{tool_name}'"}
    if not isinstance(arguments, dict):
        return {
            "success": False,
            "error": (
                f"Tool '{tool_name}' received '{type(arguments).__name__}'; "
                "expected an object."
            ),
        }
    try:
        return tool.execute(**arguments)
    except Exception as exc:
        return {"success": False, "error": str(exc)}
