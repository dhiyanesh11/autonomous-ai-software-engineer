from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from agents.debugger_agent import DebuggerAgent
from agents.executor_agent import ExecutorAgent
from agents.memory_agent import MemoryAgent
from agents.planner_agent import PlannerAgent
from agents.reviewer_agent import ReviewerAgent
from tools.prompt_builder import PromptBuilder
from utils.history_manager import HistoryManager

from .agent_context import AgentContext
from .task_state import TaskState


class EngineeringState(TypedDict, total=False):
    user_message: str
    context: AgentContext
    tasks: list[dict[str, Any]]
    task_index: int
    on_event: Any
    review_report: str
    final_reply: str


def _emit(context: AgentContext, agent: str, status: str, message: str) -> None:
    if callable(context.on_event):
        context.on_event(
            "agent_status",
            {"agent": agent, "status": status, "message": message},
        )


def retrieve_memory(state: EngineeringState) -> dict[str, Any]:
    context = AgentContext(state["user_message"], on_event=state.get("on_event"))
    _emit(context, "Memory", "running", "Retrieving context memories...")
    context.memory_context = MemoryAgent.retrieve_context(context.user_message)
    MemoryAgent.extract_preferences(context.user_message)
    _emit(context, "Memory", "completed", "Memories retrieved.")
    if context.memory_context and context.on_event:
        context.on_event("memory_context", {"context": context.memory_context})
    return {"context": context}


def plan_work(state: EngineeringState) -> dict[str, Any]:
    context = state["context"]
    _emit(context, "Planner", "running", "Generating checklist plan...")
    plan = PlannerAgent.create_plan(
        context.user_message,
        memory_context=context.memory_context,
    )
    tasks = plan.get("tasks", [])
    TaskState(tasks)
    _emit(context, "Planner", "completed", "Checklist generated.")
    if context.on_event:
        context.on_event("plan", {"tasks": tasks})
    system_prompt = PromptBuilder.build()
    if context.memory_context:
        system_prompt = f"{context.memory_context}\n{system_prompt}"
    context.history.append({"role": "system", "content": system_prompt})
    return {"tasks": tasks, "task_index": 0}


def execute_current_task(state: EngineeringState) -> dict[str, Any]:
    context = state["context"]
    tasks = state["tasks"]
    index = state["task_index"]
    task = tasks[index]
    task_state = TaskState(tasks)
    task_id = task.get("id")
    task_state.update_status(task_id, "in_progress")
    if context.on_event:
        context.on_event("agent_status", {
            "agent": "Executor",
            "status": "running",
            "message": f"Executing Task {task_id}: {task.get('description')}",
            "task_id": task_id,
        })
        context.on_event("task_status", {"task_id": task_id, "status": "in_progress"})

    task_context = {
        "task": task,
        "previous_tasks": [item for item in tasks if item.get("id", 0) < task_id],
        "completed_tasks": task_state.get_completed(),
    }
    success, modified = ExecutorAgent.execute_task(task_context, context)
    context.modified_files.update(modified)
    task_state.update_status(task_id, "completed" if success else "failed")
    if context.on_event:
        context.on_event(
            "task_status",
            {"task_id": task_id, "status": "completed" if success else "failed"},
        )
    return {"tasks": tasks, "context": context}


def advance_or_route(state: EngineeringState) -> str:
    index = state["task_index"] + 1
    tasks = state["tasks"]
    if index < len(tasks):
        return "more_tasks"
    context = state["context"]
    if context.modified_files:
        return "review"
    if context.code_changed:
        return "memory_update"
    return "finalize"


def advance_task(state: EngineeringState) -> dict[str, Any]:
    return {"task_index": state["task_index"] + 1}


def review_changes(state: EngineeringState) -> dict[str, Any]:
    context = state["context"]
    _emit(context, "Reviewer", "running", "Reviewing modified code...")
    report = ReviewerAgent.review_and_improve(
        context.modified_files,
        context.tool_manager,
    )
    if report:
        context.history.append({
            "role": "system",
            "content": (
                f"Code Review Report:\n{report}\n\n"
                "Please include code review improvements in final response."
            ),
        })
        if context.on_event:
            context.on_event("reviewer_report", {"report": report})
    _emit(context, "Reviewer", "completed", "Code review complete.")
    return {"context": context, "review_report": report}


def update_memory(state: EngineeringState) -> dict[str, Any]:
    context = state["context"]
    if context.code_changed:
        _emit(context, "Memory", "running", "Syncing memories...")
        MemoryAgent.update_summary(context.user_message, state["tasks"])
        _emit(context, "Memory", "completed", "Memories synced.")
    return {"context": context}


def finalize(state: EngineeringState) -> dict[str, Any]:
    context = state["context"]
    tasks = state["tasks"]
    report = state.get("review_report", "")
    completed = [task for task in tasks if task.get("status") == "completed"]
    failed = [task for task in tasks if task.get("status") == "failed"]
    files = ", ".join(sorted(context.modified_files)) if context.modified_files else "None"

    reply = (
        f"Pipeline complete.\n"
        f"✅ {len(completed)}/{len(tasks)} tasks completed.\n"
        f"📁 Files modified: {files}\n"
    )
    if not context.modified_files:
        _emit(context, "Reviewer", "skipped", "No files modified — Reviewer not needed.")
    if not context.code_changed:
        _emit(context, "Memory", "skipped", "No code changes — Memory update not needed.")
    if context.execution_failed:
        reply += "🔧 Debugger was invoked to self-heal execution failures.\n"
    if failed:
        reply += f"⚠️ {len(failed)} task(s) failed: {', '.join(str(t['id']) for t in failed)}\n"
    if report:
        reply += f"\n🔍 Code Review:\n{report}"

    if context.on_event:
        context.on_event("pipeline_routing", {
            "debugger_invoked": context.execution_failed,
            "reviewer_invoked": bool(context.modified_files),
            "memory_updated": context.code_changed,
        })
        context.on_event("final_reply", {"reply": reply})
    _emit(context, "Manager", "completed", "Task complete.")

    try:
        HistoryManager.add_record({
            "prompt": context.user_message,
            "response": reply,
            "tasks": tasks,
            "files_modified": list(context.modified_files),
            "review_report": report,
            "routing": {
                "debugger_invoked": context.execution_failed,
                "reviewer_invoked": bool(context.modified_files),
                "memory_updated": context.code_changed,
            },
        })
    except Exception as exc:
        print(f"[Orchestrator Warning] Failed to save history: {exc}")
    return {"final_reply": reply}


def _route_after_tasks(state: EngineeringState) -> str:
    if state["task_index"] < len(state["tasks"]):
        return "execute"
    context = state["context"]
    if context.modified_files:
        return "review"
    if context.code_changed:
        return "memory_update"
    return "finalize"


def build_engineering_graph():
    graph = StateGraph(EngineeringState)
    graph.add_node("retrieve_memory", retrieve_memory)
    graph.add_node("plan", plan_work)
    graph.add_node("execute", execute_current_task)
    graph.add_node("advance", advance_task)
    graph.add_node("review", review_changes)
    graph.add_node("memory_update", update_memory)
    graph.add_node("finalize", finalize)

    graph.add_edge(START, "retrieve_memory")
    graph.add_edge("retrieve_memory", "plan")
    graph.add_conditional_edges(
        "plan",
        lambda state: "execute" if state["tasks"] else "finalize",
        {"execute": "execute", "finalize": "finalize"},
    )
    graph.add_edge("execute", "advance")
    graph.add_conditional_edges(
        "advance",
        _route_after_tasks,
        {
            "execute": "execute",
            "review": "review",
            "memory_update": "memory_update",
            "finalize": "finalize",
        },
    )
    graph.add_conditional_edges(
        "review",
        lambda state: "memory_update" if state["context"].code_changed else "finalize",
        {"memory_update": "memory_update", "finalize": "finalize"},
    )
    graph.add_edge("memory_update", "finalize")
    graph.add_edge("finalize", END)
    return graph.compile()


engineering_graph = build_engineering_graph()
