# 🤖 Autonomous AI Software Engineer

An autonomous AI coding assistant built from scratch using FastAPI, React, and modern LLMs. This project gradually evolves from a simple AI chatbot into a multi-agent software engineer capable of planning, writing, debugging, reviewing, and executing code.

> **Current Version:** V1.0 ✅

---

# 🚀 Vision

Instead of building another AI wrapper, this project focuses on learning and implementing the core concepts behind modern AI coding assistants such as:

- Cursor
- Claude Code
- Devin
- Windsurf
- Cline

The goal is to understand **how these systems work internally** by building one from scratch.

---

# ✨ Features

| Version | Status | Features |
|----------|--------|----------|
| V0.1 | ✅ | AI Chat |
| V0.2 | ✅ | Secure Workspace + File Tool System |
| V0.3 | ✅ | LLM Tool Calling (Agent Loop) |
| V0.4 | ✅ | Terminal Execution |
| V0.5 | ✅ | Workspace Code Generation |
| V0.6 | ✅ | Planner Agent |
| V0.7 | ✅ | Memory (RAG) |
| V0.8 | ✅ | Auto Debugging & Self-Healing |
| V0.9 | ✅ | Code Review & QA |
| V1.0 | ✅ | Multi-Agent AI Software Engineer |

---

# 🏗 Architecture

```
                    User
                      │
                      ▼
               React Frontend
                      │
               POST /chat API
                      │
                      ▼
                FastAPI Backend
                      │
                 Chat Agent
                      │
                 LLM Service
                      │
                 Tool Manager
              ┌───────┴────────┐
              │                │
         File Tools        OpenRouter API
         Terminal Tools        │
              │                │
              ▼                ▼
          Workspace      Qwen3 Coder

```

---

# 📂 Project Structure

```

autonomous-ai-software-engineer/

├── backend/
│   ├── agents/
│   │   ├── chat_agent.py
│   │   └── planner_agent.py
│   ├── api/
│   ├── debugger/
│   │   ├── debugger_agent.py
│   │   ├── error_parser.py
│   │   └── retry_manager.py
│   ├── reviewer/
│   │   ├── reviewer_agent.py
│   │   ├── review_prompt.py
│   │   └── review_report.py
│   ├── models/
│   ├── services/
│   ├── tools/
│   │   ├── base.py
│   │   ├── file_tools.py
│   │   ├── terminal_tools.py
│   │   ├── manager.py
│   │   ├── registry.py
│   │   └── README.md
│   ├── utils/
│   ├── workspace/
│   ├── config.py
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
├── docker/
├── vector_db/
└── README.md

```

---

# ⚙️ Tech Stack

## Backend

- FastAPI
- Python
- OpenAI SDK
- Pydantic
- Uvicorn

## AI

- OpenRouter
- Qwen3 Coder

## Frontend *(Coming Soon)*

- React
- TypeScript
- Tailwind CSS
- Monaco Editor

## Future Technologies

- ChromaDB
- LlamaIndex
- Docker
- AsyncIO

---

# 🧠 Current Features

### ✅ AI Chat

- FastAPI REST API
- OpenRouter Integration
- Qwen3 Coder
- Modular Backend
- Logging
- Error Handling

### ✅ Tool System

- Tool Abstraction (BaseTool)
- Tool Registry
- Tool Manager
- Secure Workspace Sandbox
- Read File
- Write File
- Delete File
- List Files
- Structured JSON Responses

### ✅ Terminal Execution

- Common execution base class helper (`TerminalTool`)
- Execution time tracking and configurable timeouts
- Process management using subprocess list-based args and shell=False safety
- `run_command` with built-in safety block on dangerous commands
- `run_python` to execute Python scripts
- `run_pip` to manage package installations
- `run_npm` to run Node packages (with Windows specific compatibility)
- `run_git` to interact with source control

---

# 🛣 Roadmap

## ✅ V0.1

- AI Chat
- FastAPI Backend
- OpenRouter Integration

---

## ✅ V0.2

Workspace Management

- Read Files
- Write Files
- Delete Files
- List Directory

---

## ✅ V0.3

LLM Tool Calling

- Function Calling
- Tool Selection
- Tool Execution Loop
- AI Uses Tools Automatically

---

## ✅ V0.4

Terminal Execution

- Execute arbitrary shell commands (with command safety checks)
- Run Python, Pip, NPM, and Git tools
- Process isolation, timeouts, and execution time measurements

---

## ✅ V0.5

Workspace Code Generation

- Multi-file project scaffolding using composable tools
- Workspace editing (inspecting context, reading files, appending/modifying, running, and verifying)
- `create_directory` and `path_exists` tools for workspace exploration

---

## ✅ V0.6

Planner Agent

- Decomposes user requests into independent executable tasks before entering execution
- Returns structured JSON plan with ordered tasks, tracking statuses (`pending`, `in_progress`, `completed`, `failed`)
- Implemented decoupled worker `execute_task` inside `ChatAgent` with dynamic task context execution

---

## ✅ V0.7

Memory (RAG + Workspace Memory)

- Separate vector stores for `code_memory`, `project_memory`, and `conversation_memory`
- Top-K RAG context search injection to feed the Planner Agent with workspace history
- Developer preference filtering and automatic task-end code summaries to avoid redundant LLM calls
- Persistent ChromaDB indexing with updated_at/path metadata versioning

---

## ✅ V0.8

Auto Debugging & Self-Healing

- Traceback parser (`ErrorParser`) to extract target files, lines, and error types
- Automated self-healing loop executing up to 3 retries under retry manager protection
- File backup and rollback system to revert buggy modifications and preserve sandbox files on failure
- Recoveries from missing package dependencies by automatically invoking pip installations

---

## ✅ V0.9

Code Review & Quality Assurance

- Static code analysis for formatting, readability, performance, security, and best practices
- Auto-refactoring pipeline applying safe fixes (unused imports, range loops, redundant checks)
- Suggestions-only report logging for high-risk warnings (secrets, database/auth configuration)
- Synchronized code memory updates reflecting post-review refactored file content

---

## ✅ V1.0

Multi-Agent Autonomous AI Software Engineer

- **ManagerAgent**: Entry point orchestrating pipeline context and histories.
- **PlannerAgent**: Decomposes user request into structured checklists.
- **ExecutorAgent**: Executes tools in task-scoped histories to optimize model outputs.
- **DebuggerAgent**: Self-heals failures and handles package recovery.
- **ReviewerAgent**: Performs code review and applies safe refactorings.
- **MemoryAgent**: Exposes RAG searches and preference extractions.
- **Orchestration**: Managed in `backend/workflow/` via context and state objects.

---

# 🚀 Getting Started

## Clone Repository

```bash
git clone https://github.com/dhiyanesh11/autonomous-ai-software-engineer.git

cd autonomous-ai-software-engineer
```

## Backend Setup

```bash
cd backend

python -m venv venv
```

### Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create `.env`

```env
OPENROUTER_API_KEY=your_api_key_here

MODEL=qwen/qwen3-coder

MAX_TOKENS=512

TEMPERATURE=0.2
```

Run

```bash
uvicorn main:app --reload
```

Open

```
http://127.0.0.1:8000/docs
```

---

# 📸 Screenshots

### V0.1

*(Coming Soon)*

---

# 🎯 Learning Objectives

This project is designed to learn:

- Agentic AI
- Tool Calling
- LLM APIs
- Prompt Engineering
- FastAPI
- React
- Vector Databases
- Retrieval-Augmented Generation (RAG)
- Multi-Agent Systems
- Autonomous AI Workflows
- Production Software Architecture

---

# 📌 Future Improvements

- React Chat Interface
- Monaco Code Editor
- Terminal Emulator
- Docker Sandbox
- Git Integration
- Streaming Responses
- Voice Interface
- Multi-Model Support
- Plugin System

---

# 📄 License

This project is licensed under the MIT License.

---

# 👨‍💻 Author

**Sai Dhiyanesh**

Computer Science Engineering Student

Building an autonomous AI software engineer from scratch to learn modern Agentic AI systems.