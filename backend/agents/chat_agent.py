import json
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

from services.llm import LLMService
from tools.prompt_builder import PromptBuilder
from tools.manager import ToolManager
from utils.parser import Parser
from agents.planner_agent import PlannerAgent
from memory.memory_manager import MemoryManager


class ChatAgent:

    tool_manager = ToolManager()
    memory_manager = MemoryManager()

    @staticmethod
    def run(user_message: str):
        """
        Public entry point of the agent.
        Generates an execution plan and runs the tasks sequentially.
        """
        # 1. Search relevant memories for context injection
        print("\n--- Searching Memory for Context ---")
        memory_context = ChatAgent.memory_manager.search(user_message, top_k=5)
        if memory_context:
            print(f"Retrieved Memory Context:\n{memory_context}")

        # 2. Extract and store any developer preferences
        ChatAgent.memory_manager.extract_and_store_preferences(user_message)

        # 3. Invoke Planner Agent with context
        print("\n--- Invoking Planner Agent ---")
        try:
            plan = PlannerAgent.create_plan(user_message, memory_context=memory_context)
            tasks = plan.get("tasks", [])
            print(f"Generated Plan:\n{json.dumps(plan, indent=2)}")
        except Exception as e:
            print(f"Planning failed: {e}. Falling back to single execution task.")
            tasks = [
                {
                    "id": 1,
                    "description": user_message,
                    "status": "pending"
                }
            ]

        # Initialize the conversation history with the system prompt
        system_prompt = PromptBuilder.build()

        # Prepend memory context to the system prompt if present, so the executor also knows it
        if memory_context:
            system_prompt = f"{memory_context}\n{system_prompt}"

        messages = [
            {
                "role": "system",
                "content": system_prompt,
            }
        ]

        # 4. Sequentially execute each task
        all_modified_files = set()
        for task in tasks:
            task["status"] = "in_progress"
            task_id = task["id"]
            description = task["description"]

            print(f"\n--- Executing Task {task_id}: {description} ---")

            # Construct task context
            task_context = {
                "task": task,
                "previous_tasks": [t for t in tasks if t["id"] < task_id],
                "completed_tasks": [t for t in tasks if t["status"] == "completed"]
            }

            # Execute current task
            success, response, task_modified_files = ChatAgent.execute_task(task_context, messages)
            all_modified_files.update(task_modified_files)

            if success:
                task["status"] = "completed"
            else:
                task["status"] = "failed"
                print(f"Task {task_id} failed. Aborting plan execution.")
                break

        # V0.9 Code Review & Quality Assurance
        if all_modified_files:
            print("\n--- Initiating Code Review & QA ---")
            from reviewer.reviewer_agent import ReviewerAgent
            review_report = ReviewerAgent.review_and_improve(all_modified_files, ChatAgent.tool_manager)

            if review_report:
                messages.append({
                    "role": "system",
                    "content": f"Code Review Report:\n{review_report}\n\nPlease include code review improvements and results in the final summary."
                })

        # 5. Generate and store/update project summary
        ChatAgent.memory_manager.update_project_summary(user_message, tasks)

        # 6. Generate a final summary response
        print("\n--- Generating Final Summary ---")
        summary_prompt = (
            f"All tasks in the plan have been processed.\n"
            f"Final Plan State:\n{json.dumps({'tasks': tasks}, indent=2)}\n\n"
            f"Provide a final response summarizing the completed work, files modified, and the final state."
        )
        messages.append({
            "role": "user",
            "content": summary_prompt
        })

        summary_response = LLMService.chat(messages=messages)
        print(f"Final Summary:\n{summary_response}")
        return summary_response

    @staticmethod
    def execute_task(task_context: dict, messages: list) -> tuple[bool, str]:
        """
        Internal worker that executes a single task's tool loop.
        """
        task_instruction = (
            f"Please execute the current task.\n"
            f"Task Context:\n{json.dumps(task_context, indent=2)}\n\n"
            f"Use the appropriate tools to complete this task. Once this specific task is fully done, "
            f"conclude your response without requesting further actions."
        )

        messages.append({
            "role": "user",
            "content": task_instruction
        })

        max_iterations = 10
        task_completed = False
        last_response = ""
        modified_files = set()

        for iteration in range(1, max_iterations + 1):
            print(f"  [Iteration {iteration}]...")

            # Call the LLM with the conversation history
            response = LLMService.chat(messages=messages)
            print(f"  LLM Response:\n{response}")
            last_response = response

            # Parse the response for a tool call
            tool_call = Parser.parse(response)

            if tool_call is not None and "tool" in tool_call:
                tool_name = tool_call["tool"]
                arguments = tool_call.get("arguments", {})

                # Track file modifications for memory updates at task-end
                if tool_name == "write_file" and "path" in arguments:
                    modified_files.add(arguments["path"])
                elif tool_name == "delete_file" and "path" in arguments:
                    ChatAgent.memory_manager.delete_file_summary(arguments["path"])

                print(f"  Executing tool '{tool_name}' with arguments: {arguments}")

                # Execute the tool
                result = ChatAgent.tool_manager.execute(tool_name, arguments)

                # Intercept process or execution failures
                is_exec_tool = tool_name in ["run_command", "run_python", "run_pip", "run_npm", "run_git"]
                if is_exec_tool and (not result.get("success", False) or result.get("exit_code", 0) != 0):
                    print(f"  [Debugger] Tool failure detected for '{tool_name}'. Intercepting for self-healing...")
                    from debugger.debugger_agent import DebuggerAgent
                    result = DebuggerAgent.debug_and_retry(
                        tool_name=tool_name,
                        arguments=arguments,
                        failed_result=result,
                        task_description=task_context.get("task", {}).get("description", "Execute command"),
                        tool_manager=ChatAgent.tool_manager
                    )

                print(f"  Tool Result:\n{result}")

                # Append assistant's tool request to history
                messages.append({
                    "role": "assistant",
                    "content": response
                })

                # Append the observation to history
                messages.append({
                    "role": "user",
                    "content": f"Observation:\n\nTool: {tool_name}\n\nResult:\n{json.dumps(result)}"
                })
            else:
                print("  Task final response received.")
                messages.append({
                    "role": "assistant",
                    "content": response
                })
                task_completed = True
                break

        # Summarize modified files at the end of task run
        for path in modified_files:
            ChatAgent.memory_manager.update_file_summary(path)

        if not task_completed:
            print("  Warning: Iteration limit reached for task.")
            messages.append({
                "role": "assistant",
                "content": "Error: Maximum iteration limit reached without concluding task."
            })
            return False, "Error: Maximum iteration limit reached without concluding task.", modified_files

        return True, last_response, modified_files