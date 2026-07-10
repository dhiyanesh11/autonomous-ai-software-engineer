from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    OPENROUTER_API_KEY: str
    MODEL: str

    MAX_TOKENS: int = 512
    TEMPERATURE: float = 0.2

    class Config:
        env_file = ".env"


settings = Settings()