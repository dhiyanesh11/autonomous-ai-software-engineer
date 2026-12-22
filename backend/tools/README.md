# Workspace operations and MCP

Workspace file and terminal operations are exposed to the LangChain agent through the local MCP server in `backend/mcp_server.py`. The server runs over stdio and is started by LangChain's MCP adapter for an agent task.

## Available operations

The MCP server exposes a single structured dispatcher, `execute_project_tool`. Its `tool_name` selects a registered operation and `arguments` provides that operation's inputs.

| Operation | Purpose |
| --- | --- |
| `read_file` | Read a file inside the workspace. |
| `write_file` | Create or overwrite a workspace file. |
| `delete_file` | Delete a workspace file. |
| `list_files` | List workspace files and folders. |
| `create_directory` | Create a directory in the workspace. |
| `path_exists` | Check a workspace path. |
| `run_command` | Run an allowed command in the workspace. |
| `run_python` | Run a Python script in the workspace. |
| `run_pip` | Install or manage Python packages. |
| `run_npm` | Run npm operations in the workspace. |
| `run_git` | Run Git operations in the workspace. |

## Flow

```text
LangGraph workflow
  -> LangChain task agent
  -> MCPAdapter
  -> backend/mcp_server.py (stdio)
  -> workspace operation implementation
  -> backend/workspace/
```

The MCP server delegates to the existing operation implementations. The model does not receive direct filesystem or subprocess access. File operations validate paths under the configured workspace; terminal operations use bounded subprocess calls, timeouts, and command checks. Debugging retries call the same registered operation implementation through `services/tool_execution.py`.

## Configuration and launch

The task agent launches `backend/mcp_server.py` automatically through LangChain's MCP adapter. Install the backend requirements before running the FastAPI application. No separate MCP server process or network endpoint is needed.

For model, Ollama, and OpenRouter configuration, see the root [README](../../README.md).
