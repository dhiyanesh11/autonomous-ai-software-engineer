import json
from services.llm import LLMService
from utils.parser import Parser

PLANNER_SYSTEM_PROMPT = """You are an AI Software Engineering Planning Agent.

Your ONLY job is to decompose the user's request into a sequence of concrete, EXECUTABLE, ACTIONABLE tasks.

CRITICAL RULES:
1. ONLY include tasks that WRITE, CREATE, MODIFY, or RUN something (write_file, run_command, run_pip, etc.)
2. NEVER include tasks that only READ, CHECK, VERIFY, INSPECT, or NAVIGATE. These cause hangs.
   BAD: "check if file exists", "navigate to folder", "verify file contents", "open file to see", "ensure X is configured"
3. Every task must result in a new file being written or a command being executed.
4. Keep tasks small and focused: one file per write task, or one command per run task.
5. Always start with creating any required directories first via run_command mkdir.

GOOD task examples:
- "Create the directory structure for the todo_api project"
- "Write main.py with FastAPI CRUD endpoints for todo items"
- "Write database.py with SQLAlchemy SQLite configuration"
- "Write auth.py with JWT user registration and login"
- "Write requirements.txt with all needed dependencies"
- "Run pip install -r requirements.txt to install dependencies"

BAD task examples - NEVER generate these:
- "Navigate to the todo_api folder"
- "Open main.py to verify it contains a Flask application"
- "Check if auth.py has login functions"
- "Ensure SQLite is configured as the database"
- "Verify that CRUD endpoints exist in main.py"

You MUST return ONLY a valid JSON object. Do NOT wrap it in markdown. Do NOT add any text before or after the JSON.

Structure:
{
  "tasks": [
    {
      "id": 1,
      "description": "Task description here",
      "status": "pending"
    },
    {
      "id": 2,
      "description": "Another task description here",
      "status": "pending"
    }
  ]
}
"""


class PlannerAgent:

    @staticmethod
    def create_plan(user_message: str, memory_context: str = "") -> dict:
        """
        Decomposes a user request into a structured JSON plan with ordered tasks.
        """
        user_content = f"Decompose the following request into actionable build tasks:\n{user_message}"
        if memory_context:
            user_content = f"{memory_context}\n{user_content}"

        messages = [
            {
                "role": "system",
                "content": PLANNER_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": user_content,
            }
        ]

        response = LLMService.chat(messages=messages)
        
        # Parse using existing parser (which handles code block cleaning etc.)
        parsed = Parser.parse(response)
        if parsed is None:
            # Fallback direct raw parse
            cleaned = response.strip()
            try:
                parsed = json.loads(cleaned)
            except json.JSONDecodeError:
                # Try finding first '{' and last '}'
                start_idx = cleaned.find("{")
                end_idx = cleaned.rfind("}")
                if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                    try:
                        parsed = json.loads(cleaned[start_idx:end_idx + 1])
                    except json.JSONDecodeError as e:
                        raise ValueError(f"Failed to parse Planner response as JSON: {response}") from e
                else:
                    raise ValueError(f"Failed to locate JSON object in Planner response: {response}")

        if not isinstance(parsed, dict) or "tasks" not in parsed:
            raise ValueError(f"Invalid Planner response structure: {parsed}")

        return parsed
