from tools.base import BaseTool
from tools.file_tools import (
    ReadFileTool,
    WriteFileTool,
    DeleteFileTool,
    ListFilesTool,
    CreateDirectoryTool,
    PathExistsTool,
)
from tools.terminal_tools import (
    RunCommandTool,
    RunPythonTool,
    RunPipTool,
    RunNpmTool,
    RunGitTool,
)

TOOLS: dict[str, BaseTool] = {}


def register(tool: BaseTool) -> None:
    if tool.name in TOOLS:
        raise ValueError(f"Tool '{tool.name}' is already registered.")

    TOOLS[tool.name] = tool


register(ReadFileTool())
register(WriteFileTool())
register(DeleteFileTool())
register(ListFilesTool())
register(CreateDirectoryTool())
register(PathExistsTool())
register(RunCommandTool())
register(RunPythonTool())
register(RunPipTool())
register(RunNpmTool())
register(RunGitTool())