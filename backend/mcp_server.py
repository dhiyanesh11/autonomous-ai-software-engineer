"""MCP server exposing the workspace operations to the LangChain agent."""

import json
from typing import Any

from fastmcp import FastMCP

from services.tool_execution import execute_registered_tool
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
    result = execute_registered_tool(tool_name, arguments)
    return {
        "tool_name": tool_name,
        "arguments": arguments,
        "result": result,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
