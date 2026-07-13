import json
from services.llm import LLMService
from agents.debugger_agent import DebuggerAgent
from memory.memory_manager import MemoryManager
from utils.parser import Parser
from tools.prompt_builder import PromptBuilder


class ExecutorAgent:

    @staticmethod
    def execute_task(task_context: dict, context) -> tuple[bool, set]:
        """
        Runs the LLM loop to execute a single task using a clean, task-scoped history.
        Returns a tuple of (success_status, modified_files_set).
        """
        task_completed = False
        modified_files = set()
        last_response = ""

        # Build task-specific clean system prompt
        system_prompt = PromptBuilder.build()
        if context.memory_context:
            system_prompt = f"{context.memory_context}\n{system_prompt}"

        task_history = [
            {"role": "system", "content": system_prompt}
        ]

        # Add context about previous completed tasks
        prev_info = ""
        completed = task_context.get("completed_tasks", [])
        if completed:
            prev_info = "Completed tasks so far:\n" + "\n".join(
                [f"- {t.get('description')}" for t in completed]
            ) + "\n\n"

        task_instruction = (
            f"{prev_info}"
            f"Current Task to execute:\n"
            f"ID: {task_context['task']['id']}\n"
            f"Description: {task_context['task']['description']}\n\n"
            f"CRITICAL: When you need to call a tool, respond ONLY with valid JSON tool call format. "
            f"Do NOT wrap it in markdown code blocks. Do NOT output any conversational text before or after the JSON.\n"
            f"Use the appropriate tools to complete this task. "
            f"Once this specific task is fully done, respond with a plain text summary of what you did. "
            f"Do NOT call any tool after the task is complete — just reply with text."
        )
        task_history.append({"role": "user", "content": task_instruction})

        for iteration in range(1, 5):  # Max 4 iterations per task for speed
            print(f"  [Executor] Task Iteration {iteration}...")
            response = LLMService.chat(messages=task_history)
            last_response = response

            tool_call = Parser.parse(response)

            if tool_call is not None and "tool" in tool_call:
                tool_name = tool_call["tool"]
                arguments = tool_call.get("arguments", {})

                if tool_name == "write_file" and "path" in arguments:
                    modified_files.add(arguments["path"])
                    context.code_changed = True
                elif tool_name == "delete_file" and "path" in arguments:
                    MemoryManager().delete_file_summary(arguments["path"])

                print(f"  Executing tool '{tool_name}' with arguments: {arguments}")
                if context.on_event:
                    context.on_event("tool_start", {"tool": tool_name, "arguments": arguments})
                result = context.tool_manager.execute(tool_name, arguments)

                # Auto Debugging hook
                is_exec_tool = tool_name in ["run_command", "run_python", "run_pip", "run_npm", "run_git"]
                if is_exec_tool and (not result.get("success", False) or result.get("exit_code", 0) != 0):
                    print(f"  [Debugger] Intercepting execution failure for tool '{tool_name}'...")
                    context.execution_failed = True  # Mark that Debugger was invoked
                    result = DebuggerAgent.debug_and_retry(
                        tool_name=tool_name,
                        arguments=arguments,
                        failed_result=result,
                        task_description=task_context.get("task", {}).get("description", "Execute command"),
                        tool_manager=context.tool_manager,
                        on_event=context.on_event
                    )

                if context.on_event:
                    context.on_event("tool_complete", {"tool": tool_name, "result": result})
                print(f"  Tool Result:\n{result}")

                task_history.append({"role": "assistant", "content": response})
                task_history.append({
                    "role": "user",
                    "content": f"Observation:\n\nTool: {tool_name}\n\nResult:\n{json.dumps(result)}"
                })
            else:
                # Concluded
                task_completed = True
                break

        # Summarize modified files
        for path in modified_files:
            try:
                MemoryManager().update_file_summary(path)
            except Exception as e:
                print(f"  [Executor Warning] Failed to update summary for {path}: {e}")

        if not task_completed:
            print("  Warning: Iteration limit reached for task.")
            context.history.append({
                "role": "user",
                "content": f"Task {task_context['task']['id']} failed (iteration limit reached)."
            })
            return False, modified_files

        # Append a clean summary of what this task accomplished to the main orchestrator context
        context.history.append({
            "role": "user",
            "content": f"Task {task_context['task']['id']} ('{task_context['task']['description']}') completed. Summary: {last_response}"
        })
        return True, modified_files
