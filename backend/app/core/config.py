from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    APP_ENV: str = 'development'
    APP_NAME: str = 'CLOWNOPS'
    HOST: str = '0.0.0.0'
    PORT: int = 8000

    DATABASE_URL: str = 'sqlite:///./clownops_dev.db'
    SECRET_KEY: str = 'dev-insecure-secret-change-in-production'
    CORS_ORIGINS: str = 'http://localhost:5173,http://127.0.0.1:5173'

    MAX_PLAYERS_PER_EVENT: int = 250
    ALLOW_LATE_JOIN_AFTER_ALLOCATION: bool = False

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(',') if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
