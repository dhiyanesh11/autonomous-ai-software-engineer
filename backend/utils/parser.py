import json
import re


class Parser:

    @staticmethod
    def parse(response: str) -> dict | None:
        """
        Parses a response from the LLM to detect if it contains a tool call.
        If it does, returns a dict representation. If not, returns None.
        """
        if not response:
            return None

        cleaned = response.strip()

        # Try parsing directly
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict) and "tool" in parsed:
                return parsed
        except json.JSONDecodeError:
            pass

        # Try extracting from code blocks: ```json ... ``` or ``` ... ```
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group(1))
                if isinstance(parsed, dict) and "tool" in parsed:
                    return parsed
            except json.JSONDecodeError:
                pass

        # Try to find the first `{` and last `}`
        start_idx = cleaned.find("{")
        end_idx = cleaned.rfind("}")
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            json_str = cleaned[start_idx:end_idx + 1]
            try:
                parsed = json.loads(json_str)
                if isinstance(parsed, dict) and "tool" in parsed:
                    return parsed
            except json.JSONDecodeError:
                pass

        return None
