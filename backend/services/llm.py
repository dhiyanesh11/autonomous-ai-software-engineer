from openai import OpenAI
from config import settings

client = OpenAI(
    api_key=settings.OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
)


class LLMService:

    @staticmethod
    def chat(prompt: str):

        try:
            response = client.chat.completions.create(
                model=settings.MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": """
You are an expert software engineer.

Rules:
- Return clean, production-quality code.
- Explain only when necessary.
- Use Markdown formatting.
- Follow Python best practices.
- If returning code, wrap it in Markdown code blocks.
"""
                    },  # <-- Comma added here
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=512,
                temperature=0.2,
            )

            return response.choices[0].message.content

        except Exception as e:
            print("OpenRouter Error:", e)
            raise