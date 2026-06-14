from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    groq_api_key: str | None = None
    groq_model: str = "llama-3.3-70b-versatile"

    library_server_url: str = "http://localhost:8011"
    cafeteria_server_url: str = "http://localhost:8012"
    events_server_url: str = "http://localhost:8013"
    academics_server_url: str = "http://localhost:8014"

    frontend_origin: str = "http://localhost:5173"

    # Local SQLite database for student authentication.
    database_url: str = "sqlite:///./data/campus_auth.db"

    # Change this in production. Use a long random value.
    jwt_secret_key: str = "change-this-jwt-secret-key-for-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
