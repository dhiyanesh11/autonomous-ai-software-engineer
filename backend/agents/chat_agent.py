import json
from services.llm import LLMService
from tools.prompt_builder import PromptBuilder
from tools.manager import ToolManager
from utils.parser import Parser


class ChatAgent:

    tool_manager = ToolManager()

    @staticmethod
    def run(user_message: str):
        system_prompt = PromptBuilder.build()

        messages = [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_message,
            }
        ]

        max_iterations = 10

        for iteration in range(1, max_iterations + 1):
            print(f"\n--- Iteration {iteration} ---")

            # Call the LLM with the conversation history
            response = LLMService.chat(messages=messages)
            print(f"LLM Response:\n{response}")

            # Parse the response for a tool call
            tool_call = Parser.parse(response)

            if tool_call is not None and "tool" in tool_call:
                tool_name = tool_call["tool"]
                arguments = tool_call.get("arguments", {})

                print(f"Executing tool '{tool_name}' with arguments: {arguments}")

                # Execute the tool
                result = ChatAgent.tool_manager.execute(tool_name, arguments)
                print(f"Tool Result:\n{result}")

                # Append assistant's tool request to history
                messages.append({
                    "role": "assistant",
                    "content": response
                })

                # Append the observation to history as a user role message
                messages.append({
                    "role": "user",
                    "content": f"Observation:\n\nTool: {tool_name}\n\nResult:\n{json.dumps(result)}"
                })
            else:
                print("Final response received.")
                return response

        print("Max iterations reached.")
        return "Error: Maximum iteration limit reached without final response."