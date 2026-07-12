import json
from services.llm import LLMService
from utils.parser import Parser

PLANNER_SYSTEM_PROMPT = """You are an AI Planning Agent.

Your job is to decompose the user's request into a series of small, ordered, and independent executable tasks.
Do not execute any tools or write code. Only return a structured plan.

You MUST return ONLY a valid JSON object matching the following structure.
Do NOT wrap the JSON in markdown blocks (e.g. do NOT use ```json ... ```).
Do NOT include any extra text, explanations, or dialogue.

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
        user_content = f"Decompose the following request:\n{user_message}"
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
