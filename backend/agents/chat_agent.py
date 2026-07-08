from services.llm import LLMService


class ChatAgent:

    @staticmethod
    def run(user_message: str):

        response = LLMService.chat(user_message)

        return response