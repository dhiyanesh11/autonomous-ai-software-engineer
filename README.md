# Autonomous AI Software Engineer

An autonomous AI coding assistant that plans software tasks, modifies files, runs commands, debugs failures, reviews code, and keeps workspace memory. The backend uses LangGraph for workflow orchestration, LangChain for model and agent interfaces, and MCP for workspace tools.

## Architecture

```mermaid
flowchart TD
    U[User] --> API[FastAPI]
    API --> G[LangGraph engineering workflow]
    G --> M[Memory and planning agents]
    G --> A[LangChain task agent]
    A --> MCP[MCP workspace tool server]
    MCP --> T[File and terminal operations]
    T --> W[Project workspace]
    A --> L[Configured chat model]
    G --> R[Review and summary]
```

The graph retrieves workspace memory, creates a task plan, runs tasks through a LangChain agent, invokes the debugger on failed execution tools, reviews changed files, updates memory, and returns a summary. LangChain discovers workspace operations from the local MCP server. MCP server tools dispatch to the project's file and terminal operations, which retain workspace path checks and command safety rules.

## Model

The default is **Qwen3 4B**, configured for local inference through Ollama with the `qwen3:4b` model tag. Ollama's standard tag uses a Q4_K_M quantization for a compact local model. Set `MODEL` to select another provider-specific or custom fine-tuned model ID.

The model layer uses LangChain's OpenAI-compatible chat interface. The default Ollama endpoint is `http://localhost:11434/v1`; OpenRouter can be selected with `LLM_PROVIDER=openrouter`.

## Main components

- **LangGraph workflow** in `backend/workflow/graph.py`: memory retrieval, planning, task execution, review, memory update, and finalization.
- **LangChain task agent** in `backend/agents/executor_agent.py`: executes a task using tools discovered from MCP.
- **MCP server** in `backend/mcp_server.py`: exposes registered workspace operations to the agent over local stdio.
- **Model adapter** in `backend/services/llm.py`: configures LangChain's chat model for Ollama or OpenRouter.
- **Workspace operations** in `backend/tools/`: safe file and terminal functionality used by the MCP server.
- **FastAPI API** in `backend/api/`: REST and WebSocket endpoints for tasks and status events.
- **ChromaDB memory** in `backend/memory/`: code, project, and conversation memory.

## Features

- Multi-agent planning, execution, debugging, review, and memory workflow
- Workspace file read/write/list/delete operations
- Terminal, Python, pip, npm, and Git operations with safety checks and timeouts
- MCP tool discovery between the LangChain agent and local workspace server
- LangGraph conditional routing between task execution, review, and memory updates
- ChromaDB retrieval-augmented workspace memory
- FastAPI REST and WebSocket interfaces
- Ollama local model support and OpenRouter-compatible model configuration

## Setup

### Backend

```bash
cd backend
python -m venv venv
```

Windows activation:

```powershell
venv\Scripts\Activate.ps1
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Install and start [Ollama](https://ollama.com/), then download and optionally run the default model:

```bash
ollama pull qwen3:4b
ollama run qwen3:4b
```

The app itself connects to Ollama's OpenAI-compatible API; `ollama run` is a quick local model check. The `ollama launch` command configures supported external coding tools, so it is not needed to run this FastAPI project.

Create `backend/.env`:

```env
OPENROUTER_API_KEY=ollama
LLM_PROVIDER=ollama
MODEL=qwen3:4b
OLLAMA_BASE_URL=http://localhost:11434/v1
MAX_TOKENS=512
TEMPERATURE=0.2
```

To use OpenRouter instead, set `LLM_PROVIDER=openrouter`, provide your OpenRouter key in `OPENROUTER_API_KEY`, and set `MODEL` to a model ID available to your account.

Run the backend from `backend/`:

```bash
uvicorn main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

## Current limitations

- The local MCP server runs over stdio and is launched by the task agent.
- LangGraph workflow state is currently scoped to an invocation; durable checkpoint and resume support is not configured yet.
- The frontend remains under development.

## License

MIT License.
