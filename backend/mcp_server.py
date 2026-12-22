"""MCP server exposing the workspace operations to the LangChain agent."""

import json
from typing import Any

from fastmcp import FastMCP

from tools.registry import TOOLS


mcp = FastMCP("autonomous-ai-engineer-tools")

_TOOL_CATALOG = "\n".join(
    f"- {tool.name}: {tool.description} "
    f"Arguments schema: {json.dumps(tool.parameters, ensure_ascii=False)}"
    for tool in TOOLS.values()
)


@mcp.tool(
    name="execute_project_tool",
    description=(
        "Execute one registered workspace operation. Select tool_name from the "
        "available tool catalog and pass its parameters in arguments. "
        "The operation result is returned as structured data.\n\n"
        f"Available operations:\n{_TOOL_CATALOG}"
    ),
)
def execute_project_tool(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Run a registered file or terminal operation inside the project workspace."""
    tool = TOOLS.get(tool_name)
    if tool is None:
        return {
            "tool_name": tool_name,
            "success": False,
            "error": f"Unknown workspace operation: {tool_name}",
        }
    if not isinstance(arguments, dict):
        return {
            "tool_name": tool_name,
            "success": False,
            "error": "Tool arguments must be an object.",
        }

    try:
        result = tool.execute(**arguments)
    except Exception as exc:
        result = {"success": False, "error": str(exc)}
    return {
        "tool_name": tool_name,
        "arguments": arguments,
        "result": result,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
