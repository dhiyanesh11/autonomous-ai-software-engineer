# Tools Module

## Overview

The `tools` module provides the execution layer for the Autonomous AI Software Engineer.

Instead of allowing the AI model to directly access the file system or perform actions, all operations are exposed as tools. The model requests a tool, and the backend executes it safely.

This architecture makes the system modular, secure, and easy to extend.

---

## Current Tools

| Tool | Description |
|------|-------------|
| `read_file` | Read the contents of a file from the workspace. |
| `write_file` | Create or overwrite a file inside the workspace. |
| `list_files` | List files and folders inside the workspace. |
| `delete_file` | Delete a file from the workspace. |
| `run_command` | Execute an arbitrary shell command (with safety checks). |
| `run_python` | Run a Python script located within the workspace. |
| `run_pip` | Run a pip command to install or manage Python packages. |
| `run_npm` | Run an npm command in the workspace directory. |
| `run_git` | Run a git command in the workspace directory. |

---

## Architecture

```
User
   │
   ▼
LLM (Qwen3 Coder)
   │
   ▼
Tool Manager
   │
   ▼
Tool Registry
   │
   ├── ReadFileTool
   ├── WriteFileTool
   ├── ListFilesTool
   └── DeleteFileTool
   │
   ▼
Workspace
```

---

## Folder Structure

```
tools/
│
├── __init__.py
├── base.py            # Base class for every tool
├── file_tools.py      # File operation tools
├── terminal_tools.py  # Terminal execution tools
├── registry.py        # Registers available tools
├── manager.py         # Executes requested tools
└── README.md
```

---

## Components

### BaseTool

Defines the common interface that every tool must implement.

Required method:

```python
execute(**kwargs)
```

Every tool inherits from `BaseTool`.

---

### File Tools

Contains implementations for:

- `ReadFileTool`
- `WriteFileTool`
- `ListFilesTool`
- `DeleteFileTool`

Each tool is responsible for only one file operation.

---

### Terminal Tools

Contains implementations for:

- `TerminalTool` (Helper Base)
- `RunCommandTool`
- `RunPythonTool`
- `RunPipTool`
- `RunNpmTool`
- `RunGitTool`

Features time tracking, process sandboxing, timeouts, and dangerous command blocks.

---

### Tool Registry

Stores all available tools.

Example:

```python
TOOLS = {
    "read_file": ReadFileTool(),
    "write_file": WriteFileTool(),
}
```

The registry allows tools to be added without changing the execution logic.

---

### Tool Manager

The Tool Manager acts as the single entry point for executing tools.

Responsibilities:

- Find the requested tool
- Validate it exists
- Execute it
- Return structured results

---

## Security

All file operations are restricted to the backend `workspace/` directory.

Path validation prevents directory traversal attacks such as:

```
../../Windows/System32
```

Any request outside the workspace is rejected.

---

## Response Format

Every tool returns a consistent JSON structure.

Success:

```json
{
    "success": true,
    "content": "..."
}
```

Failure:

```json
{
    "success": false,
    "error": "Reason"
}
```

---

## Design Principles

- Single Responsibility Principle
- Registry Pattern
- Tool Abstraction
- Secure Workspace Isolation
- Structured JSON Responses
- Easy Extensibility

---

## Future Tools

Planned additions:

- Code Search Tool
- Browser Tool
- Memory Tool
- Vector Database Tool