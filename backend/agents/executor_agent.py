import asyncio
import json
from pathlib import Path
from typing import Any

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

from agents.debugger_agent import DebuggerAgent
from memory.memory_manager import MemoryManager
from services.llm import chat_model
from services.tool_execution import execute_registered_tool


_EXECUTION_TOOLS = {"run_command", "run_python", "run_pip", "run_npm", "run_git"}


def _content_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict)
        )
    return str(content)


def _tool_envelope(message: Any) -> dict | None:
    raw = _content_text(getattr(message, "content", ""))
    try:
        decoded = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return None
    if isinstance(decoded, dict):
        return decoded
    return None


async def _run_task_agent(task_instruction: str, system_prompt: str) -> dict:
    server_script = Path(__file__).resolve().parent.parent / "mcp_server.py"
    async with MCPAdapter(server_script) as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(
            model=chat_model,
            tools=tools,
            system_prompt=system_prompt,
        )
        return await agent.ainvoke(
            {"messages": [{"role": "user", "content": task_instruction}]},
            config={"recursion_limit": 16},
        )


class ExecutorAgent:

    @staticmethod
    def execute_task(task_context: dict, context) -> tuple[bool, set]:
        """Run one task using a LangChain agent connected to the project MCP server."""
        modified_files = set()
        task = task_context["task"]
        task_id = task["id"]

        system_prompt = (
            "You are an autonomous software engineering agent. Use the "
            "execute_project_tool MCP tool for all workspace operations. Choose "
            "a registered operation by its exact tool_name and pass its inputs "
            "inside arguments. Work only within the configured workspace. Report "
            "what you completed and any failures plainly."
        )
        if context.memory_context:
            system_prompt = f"{context.memory_context}\n{system_prompt}"

        completed = task_context.get("completed_tasks", [])
        previous = ""
        if completed:
            previous = "Completed tasks so far:\n" + "\n".join(
                f"- {item.get('description')}" for item in completed
            ) + "\n\n"

        task_instruction = (
            f"{previous}Current task:\n"
            f"ID: {task_id}\n"
            f"Description: {task.get('description')}\n\n"
            "Complete this task using the available MCP workspace tool. "
            "Do not claim a tool action succeeded unless its result confirms it."
        )

        if context.on_event:
            context.on_event("agent_status", {
                "agent": "Executor",
                "status": "running",
                "message": f"Executing Task {task_id}: {task.get('description')}",
                "task_id": task_id,
            })

        try:
            response = asyncio.run(_run_task_agent(task_instruction, system_prompt))
        except Exception as exc:
            print(f"  [Executor Error] LangChain/MCP run failed: {exc}")
            return False, modified_files

        messages = response.get("messages", [])
        final_response = ""
        task_success = True
        for message in messages:
            message_type = getattr(message, "type", "")
            if message_type == "ai":
                text = _content_text(getattr(message, "content", ""))
                if text:
                    final_response = text
                continue
            if message_type != "tool":
                continue

            envelope = _tool_envelope(message)
            if not envelope:
                continue
            tool_name = envelope.get("tool_name")
            arguments = envelope.get("arguments", {})
            result = envelope.get("result", {})
            if not isinstance(arguments, dict) or not isinstance(result, dict):
                continue

            if context.on_event:
                context.on_event("tool_start", {
                    "tool": tool_name,
                    "arguments": arguments,
                })

            if tool_name == "write_file" and result.get("success") and arguments.get("path"):
                modified_files.add(arguments["path"])
                context.code_changed = True
            elif tool_name == "delete_file" and result.get("success") and arguments.get("path"):
                MemoryManager().delete_file_summary(arguments["path"])

            failed = (
                tool_name in _EXECUTION_TOOLS
                and (
                    not result.get("success", False)
                    or result.get("exit_code", 0) != 0
                )
            )
            if failed:
                context.execution_failed = True
                result = DebuggerAgent.debug_and_retry(
                    tool_name=tool_name,
                    arguments=arguments,
                    failed_result=result,
                    task_description=task.get("description", "Execute command"),
                    on_event=context.on_event,
                )
                if not result.get("success", False) or result.get("exit_code", 0) != 0:
                    task_success = False

            if context.on_event:
                context.on_event("tool_complete", {"tool": tool_name, "result": result})

        for path in modified_files:
            try:
                MemoryManager().update_file_summary(path)
            except Exception as exc:
                print(f"  [Executor Warning] Failed to update summary for {path}: {exc}")

        if context.on_event:
            context.on_event("agent_status", {
                "agent": "Executor",
                "status": "completed" if task_success else "failed",
                "message": f"Task {task_id} finished.",
                "task_id": task_id,
            })

        context.history.append({
            "role": "user",
            "content": (
                f"Task {task_id} ('{task.get('description')}') finished. "
                f"Summary: {final_response}"
            ),
        })
        return task_success, modified_files
