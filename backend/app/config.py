from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    elevenlabs_api_key: str = ""
    elevenlabs_agent_id: str = ""
    database_url: str = "sqlite:///./french_quiz.db"
    cors_origins: list[str] = ["http://localhost:5173"]


settings = Settings()
