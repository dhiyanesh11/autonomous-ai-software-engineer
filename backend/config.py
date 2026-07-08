from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    OPENROUTER_API_KEY: str
    MODEL: str

    class Config:
        env_file = ".env"


settings = Settings()