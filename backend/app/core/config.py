from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "ShopPulse API"
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/shoppulse"
    DEFAULT_TENANT_SLUG: str = "demo-retail"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    DEAD_STOCK_DAYS: int = 45
    DEFAULT_CONFIDENCE_Z: float = 1.645
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"


settings = Settings()