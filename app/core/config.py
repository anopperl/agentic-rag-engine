from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    api_key: str
    database_url: str
    model: str
    base_url: str
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8")

settings = Settings()


@lru_cache
def get_settings() -> Settings:
    return settings
