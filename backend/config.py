from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    OPENROUTER_API_KEY: str
    MODEL: str

    MAX_TOKENS: int = 512
    TEMPERATURE: float = 0.2
    COMMAND_TIMEOUT: int = 30

    class Config:
        import os
        from pathlib import Path
        env_file = Path(__file__).resolve().parent / ".env"


settings = Settings()