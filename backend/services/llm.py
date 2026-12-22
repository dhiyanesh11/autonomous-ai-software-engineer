from langchain_openai import ChatOpenAI
from config import settings


def _build_chat_model() -> ChatOpenAI:
    """Build the LangChain chat model for the configured provider."""
    provider = settings.LLM_PROVIDER.lower()
    if provider == "ollama" or settings.OPENROUTER_API_KEY.lower() == "ollama":
        return ChatOpenAI(
            model=settings.MODEL,
            api_key="ollama",
            base_url=settings.OLLAMA_BASE_URL,
            max_tokens=settings.MAX_TOKENS,
            temperature=settings.TEMPERATURE,
        )

    return ChatOpenAI(
        model=settings.MODEL,
        api_key=settings.OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
        max_tokens=settings.MAX_TOKENS,
        temperature=settings.TEMPERATURE,
    )


chat_model = _build_chat_model()


class LLMService:
    """Compatibility facade for existing agents backed by LangChain."""

    @staticmethod
    def chat(system_prompt: str = None, user_prompt: str = None, messages: list = None):
        if messages is None:
            if system_prompt is None or user_prompt is None:
                raise ValueError(
                    "Either 'messages' must be provided, or both 'system_prompt' "
                    "and 'user_prompt' must be provided."
                )
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]

        try:
            response = chat_model.invoke(messages)
            content = response.content
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                return "".join(
                    block.get("text", "")
                    for block in content
                    if isinstance(block, dict)
                )
            return str(content)
        except Exception as e:
            print("LangChain model error:", e)
            raise
