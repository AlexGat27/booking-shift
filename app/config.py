from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://booking:booking@localhost:5432/booking"
    secret_key: str = "alexgat-secret-key"
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"


settings = Settings()
