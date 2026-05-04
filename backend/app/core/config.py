from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROJECT_NAME: str = "GameLytiq API"
    VERSION: str = "0.1.0"

    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/gamelytiq"

    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]

    SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8 hours

    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    ASTROMESH_AGENTS_DIR: str = "../astromesh/config/agents"
    ASTROMESH_PROVIDERS_DIR: str = "../astromesh/config/providers"

    @property
    def docs_enabled(self) -> bool:
        return self.ENVIRONMENT != "production"


settings = Settings()
