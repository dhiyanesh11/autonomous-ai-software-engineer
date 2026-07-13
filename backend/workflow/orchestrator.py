import json
from agents.planner_agent import PlannerAgent
from agents.executor_agent import ExecutorAgent
from agents.reviewer_agent import ReviewerAgent
from agents.memory_agent import MemoryAgent
from .agent_context import AgentContext
from .task_state import TaskState
from tools.prompt_builder import PromptBuilder
from services.llm import LLMService


# ---------------------------------------------------------------------------
# Helper: emit an agent_status event (safe — checks on_event is callable)
# ---------------------------------------------------------------------------
def _emit(context: AgentContext, agent: str, status: str, message: str):
    if context.on_event:
        context.on_event("agent_status", {"agent": agent, "status": status, "message": message})


class Orchestrator:

    @staticmethod
    def run_pipeline(user_message: str, on_event=None) -> str:
        """
        Coordinates the multi-agent pipeline with conditional routing.

        Only the agents that are actually needed are invoked:
          Manager → Planner → Executor
            → Debugger        (only on execution failure)
            → Reviewer        (only if files were modified)
            → Memory update   (only if code actually changed)
            → Final Summary
        """
        # ── 1. Initialize Context ──────────────────────────────────────────
        context = AgentContext(user_message, on_event=on_event)

        # ── 2. Memory Context Retrieval (always — needed before planning) ──
        _emit(context, "Memory", "running", "Retrieving context memories...")
        print("\n--- Memory Agent Context Retrieval ---")
        context.memory_context = MemoryAgent.retrieve_context(user_message)
        MemoryAgent.extract_preferences(user_message)
        _emit(context, "Memory", "completed", "Memories retrieved.")
        if context.memory_context and context.on_event:
            context.on_event("memory_context", {"context": context.memory_context})

        # ── 3. Create Plan ─────────────────────────────────────────────────
        _emit(context, "Planner", "running", "Generating checklist plan...")
        print("\n--- Planner Agent Generating Execution Plan ---")
        plan = PlannerAgent.create_plan(user_message, memory_context=context.memory_context)
        tasks = plan.get("tasks", [])
        task_state = TaskState(tasks)
        print(f"Generated Plan:\n{json.dumps(plan, indent=2)}")
        _emit(context, "Planner", "completed", "Checklist generated.")
        if context.on_event:
            context.on_event("plan", {"tasks": tasks})

        # ── 4. Initialize History with System Prompt ───────────────────────
        system_prompt = PromptBuilder.build()
        if context.memory_context:
            system_prompt = f"{context.memory_context}\n{system_prompt}"

        context.history.append({"role": "system", "content": system_prompt})

        # ── 5. Execute Tasks (Debugger fires automatically inside Executor) ─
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
                print(f"Task {task_id} failed. Continuing with remaining tasks.")

        # ── 6. Conditional: Reviewer (only when files were modified) ────────
        review_report = ""
        if context.modified_files:
            _emit(context, "Reviewer", "running", "Reviewing modified code...")
            print("\n--- Reviewer Agent Quality Check ---")
            review_report = ReviewerAgent.review_and_improve(context.modified_files, context.tool_manager)
            if review_report:
                context.history.append({
                    "role": "system",
                    "content": f"Code Review Report:\n{review_report}\n\nPlease include code review improvements in final response."
                })
                if context.on_event:
                    context.on_event("reviewer_report", {"report": review_report})
            _emit(context, "Reviewer", "completed", "Code review complete.")
        else:
            # No files modified — skip Reviewer entirely
            _emit(context, "Reviewer", "skipped", "No files modified — Reviewer not needed.")
            print("\n--- Reviewer Agent Skipped (no files modified) ---")

        # ── 7. Conditional: Memory Update (only when code actually changed) ─
        if context.code_changed:
            _emit(context, "Memory", "running", "Syncing memories...")
            print("\n--- Memory Agent Update Summary ---")
            MemoryAgent.update_summary(user_message, task_state.tasks)
            _emit(context, "Memory", "completed", "Memories synced.")
        else:
            # Pure Q&A or read-only task — skip expensive memory update
            _emit(context, "Memory", "skipped", "No code changes — Memory update not needed.")
            print("\n--- Memory Agent Update Skipped (no code changes) ---")

        # ── 8. Build Final Summary ─────────────────────────────────────────
        completed_tasks = [t for t in task_state.tasks if t.get("status") == "completed"]
        failed_tasks    = [t for t in task_state.tasks if t.get("status") == "failed"]
        files_list      = ", ".join(context.modified_files) if context.modified_files else "None"

        final_reply = (
            f"Pipeline complete.\n"
            f"✅ {len(completed_tasks)}/{len(task_state.tasks)} tasks completed.\n"
            f"📁 Files modified: {files_list}\n"
        )
        if context.execution_failed:
            final_reply += "🔧 Debugger was invoked to self-heal execution failures.\n"
        if failed_tasks:
            final_reply += f"⚠️ {len(failed_tasks)} task(s) failed: {', '.join(str(t['id']) for t in failed_tasks)}\n"
        if review_report:
            final_reply += f"\n🔍 Code Review:\n{review_report}"

        # Emit pipeline routing summary for frontend diagnostics
        if context.on_event:
            context.on_event("pipeline_routing", {
                "debugger_invoked":  context.execution_failed,
                "reviewer_invoked":  bool(context.modified_files),
                "memory_updated":    context.code_changed,
            })

        print(f"Final Response:\n{final_reply}")
        _emit(context, "Manager", "completed", "Task complete.")
        if context.on_event:
            context.on_event("final_reply", {"reply": final_reply})

        # ── 9. Persist to History ──────────────────────────────────────────
        try:
            from utils.history_manager import HistoryManager
            HistoryManager.add_record({
                "prompt":        user_message,
                "response":      final_reply,
                "tasks":         task_state.tasks,
                "files_modified": list(context.modified_files),
                "review_report": review_report,
                "routing": {
                    "debugger_invoked": context.execution_failed,
                    "reviewer_invoked": bool(context.modified_files),
                    "memory_updated":   context.code_changed,
                }
            })
        except Exception as e:
            print(f"[Orchestrator Warning] Failed to save history: {e}")

        return final_reply
