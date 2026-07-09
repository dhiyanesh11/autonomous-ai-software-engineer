from tools.registry import TOOLS


class ToolManager:

    def execute(self, tool_name, arguments):

        tool = TOOLS.get(tool_name)

        if tool is None:
            return {
                "success": False,
                "error": f"Unknown tool '{tool_name}'"
            }

        return tool.execute(**arguments)