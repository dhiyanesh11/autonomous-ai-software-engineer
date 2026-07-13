class TaskState:

    def __init__(self, tasks: list):
        self.tasks = tasks

    def get_pending(self) -> list:
        return [t for t in self.tasks if t.get("status") == "pending"]

    def get_completed(self) -> list:
        return [t for t in self.tasks if t.get("status") == "completed"]

    def update_status(self, task_id: int, status: str):
        for task in self.tasks:
            if task.get("id") == task_id:
                task["status"] = status
                break
