from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = (
        "postgresql+asyncpg://postgres:password@localhost/abastecimento_db"
    )
    database_url_sync: str = "postgresql://postgres:password@localhost/abastecimento_db"
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # API Key para proteger rotas de ingestão
    api_key: str = "vlab-api-key-2026-secure"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
