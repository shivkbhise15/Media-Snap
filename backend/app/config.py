from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    host: str = "127.0.0.1"
    port: int = 8001
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    temp_download_dir: str = "./tmp_downloads"
    file_ttl_seconds: int = 600
    cleanup_interval_seconds: int = 60
    max_filesize_mb: int = 500

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def temp_dir_path(self) -> Path:
        return Path(self.temp_download_dir).resolve()


settings = Settings()
