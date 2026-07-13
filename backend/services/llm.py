from openai import OpenAI
from config import settings

api_key = settings.OPENROUTER_API_KEY
provider = settings.LLM_PROVIDER.lower()

if provider == "ollama" or api_key.lower() == "ollama":
    client = OpenAI(
        api_key="ollama",
        base_url=settings.OLLAMA_BASE_URL,
    )
else:
    client = OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
    )


class LLMService:

    @staticmethod
    def chat(system_prompt: str = None, user_prompt: str = None, messages: list = None):
        if messages is None:
            if system_prompt is None or user_prompt is None:
                raise ValueError("Either 'messages' must be provided, or both 'system_prompt' and 'user_prompt' must be provided.")
            messages = [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ]

        try:
            response = client.chat.completions.create(
                model=settings.MODEL,
                messages=messages,
                max_tokens=settings.MAX_TOKENS,
                temperature=settings.TEMPERATURE,
            )

            return response.choices[0].message.content

        except Exception as e:
            print("OpenRouter Error:", e)
            raise