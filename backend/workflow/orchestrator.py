import json
from agents.planner_agent import PlannerAgent
from agents.executor_agent import ExecutorAgent
from agents.reviewer_agent import ReviewerAgent
from agents.memory_agent import MemoryAgent
from .agent_context import AgentContext
from .task_state import TaskState
from tools.prompt_builder import PromptBuilder
from services.llm import LLMService


class Orchestrator:

    @staticmethod
    def run_pipeline(user_message: str, on_event=None) -> str:
        """
        Coordinates the multi-agent pipeline execution.
        """
        # 1. Initialize Context
        context = AgentContext(user_message, on_event=on_event)

        # 2. Memory Context Retrieval
        if context.on_event:
            context.on_event("agent_status", {"agent": "Memory", "status": "running", "message": "Retrieving context memories..."})
        print("\n--- Memory Agent Context Retrieval ---")
        context.memory_context = MemoryAgent.retrieve_context(user_message)
        MemoryAgent.extract_preferences(user_message)
        if context.on_event:
            context.on_event("agent_status", {"agent": "Memory", "status": "completed", "message": "Memories retrieved."})
            if context.memory_context:
                context.on_event("memory_context", {"context": context.memory_context})

        # 3. Create Plan
        if context.on_event:
            context.on_event("agent_status", {"agent": "Planner", "status": "running", "message": "Generating checklist plan..."})
        print("\n--- Planner Agent Generating Execution Plan ---")
        plan = PlannerAgent.create_plan(user_message, memory_context=context.memory_context)
        tasks = plan.get("tasks", [])
        task_state = TaskState(tasks)
        print(f"Generated Plan:\n{json.dumps(plan, indent=2)}")
        if context.on_event:
            context.on_event("agent_status", {"agent": "Planner", "status": "completed", "message": "Checklist generated."})
            context.on_event("plan", {"tasks": tasks})

        # 4. Initialize History with Prompts
        system_prompt = PromptBuilder.build()
        if context.memory_context:
            system_prompt = f"{context.memory_context}\n{system_prompt}"

        context.history.append({
            "role": "system",
            "content": system_prompt
        })

        # 5. Sequentially execute tasks
        for task in task_state.tasks:
            task_id = task.get("id")
            description = task.get("description")
            task_state.update_status(task_id, "in_progress")
            if context.on_event:
                context.on_event("agent_status", {
                    "agent": "Executor",
                    "status": "running",
                    "message": f"Executing Task {task_id}: {description}",
                    "task_id": task_id
                })
                context.on_event("task_status", {"task_id": task_id, "status": "in_progress"})

            print(f"\n--- Executing Task {task_id}: {description} ---")

            task_context = {
                "task": task,
                "previous_tasks": [t for t in task_state.tasks if t.get("id") < task_id],
                "completed_tasks": task_state.get_completed()
            }

            success, task_modified = ExecutorAgent.execute_task(task_context, context)
            context.modified_files.update(task_modified)

            if success:
                task_state.update_status(task_id, "completed")
                if context.on_event:
                    context.on_event("task_status", {"task_id": task_id, "status": "completed"})
            else:
                task_state.update_status(task_id, "failed")
                if context.on_event:
                    context.on_event("task_status", {"task_id": task_id, "status": "failed"})
                print(f"Task {task_id} failed. Aborting pipeline.")
                break

        # 6. Code Review & QA
        review_report = ""
        if context.modified_files:
            if context.on_event:
                context.on_event("agent_status", {"agent": "Reviewer", "status": "running", "message": "Reviewing modified code..."})
            print("\n--- Reviewer Agent Quality Check ---")
            review_report = ReviewerAgent.review_and_improve(context.modified_files, context.tool_manager)
            if review_report:
                context.history.append({
                    "role": "system",
                    "content": f"Code Review Report:\n{review_report}\n\nPlease include code review improvements in final response."
                })
                if context.on_event:
                    context.on_event("reviewer_report", {"report": review_report})
            if context.on_event:
                context.on_event("agent_status", {"agent": "Reviewer", "status": "completed", "message": "Code review complete."})

        # 7. Update Project Summary
        if context.on_event:
            context.on_event("agent_status", {"agent": "Memory", "status": "running", "message": "Syncing memories..."})
        print("\n--- Memory Agent Update Summary ---")
        MemoryAgent.update_summary(user_message, task_state.tasks)
        if context.on_event:
            context.on_event("agent_status", {"agent": "Memory", "status": "completed", "message": "Memories synced."})

        # 8. Generate final reply
        if context.on_event:
            context.on_event("agent_status", {"agent": "Manager", "status": "running", "message": "Synthesizing final response..."})
        print("\n--- Manager Agent Generating Final Response ---")
        summary_prompt = (
            f"All tasks in the plan have been processed.\n"
            f"Final Plan State:\n{json.dumps({'tasks': task_state.tasks}, indent=2)}\n\n"
            f"Provide a final response summarizing the completed work, files modified, and the final state."
        )
        context.history.append({
            "role": "user",
            "content": summary_prompt
        })

        final_reply = LLMService.chat(messages=context.history)
        print(f"Final Response:\n{final_reply}")
        if context.on_event:
            context.on_event("agent_status", {"agent": "Manager", "status": "completed", "message": "Task complete."})
            context.on_event("final_reply", {"reply": final_reply})

        # Save to history manager
        try:
            from utils.history_manager import HistoryManager
            HistoryManager.add_record({
                "prompt": user_message,
                "response": final_reply,
                "tasks": task_state.tasks,
                "files_modified": list(context.modified_files),
                "review_report": review_report
            })
        except Exception as e:
            print(f"[Orchestrator Warning] Failed to save history: {e}")

        return final_reply
