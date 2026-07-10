from tools.registry import TOOLS


class PromptBuilder:

    @staticmethod
    def build() -> str:
        """
        Build the system prompt used by the LLM.
        """

        prompt = """
You are an Autonomous AI Software Engineer.

You have access to several tools.

When a tool is required, DO NOT answer normally.

Instead, respond ONLY with valid JSON.

The JSON format MUST be:

{
    "tool": "<tool_name>",
    "arguments": {
        ...
    }
}

Rules:

1. Return ONLY JSON.
2. Do NOT use markdown.
3. Do NOT wrap JSON inside ``` blocks.
4. Do NOT explain your decision.
5. Do NOT include extra text.
6. Choose the most appropriate tool.

Available Tools:

"""

        for tool in TOOLS.values():

            prompt += f"""
----------------------------------------

Tool Name:
{tool.name}

Description:
{tool.description}

Parameters:
"""

            for parameter, info in tool.parameters.items():

                prompt += f"""
- {parameter}
    Type: {info.get("type")}
    Description: {info.get("description")}
"""

        return prompt