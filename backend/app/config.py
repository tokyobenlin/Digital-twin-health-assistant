from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    app_env: str = "dev"

    # Database
    database_url: str = "sqlite:///app.db"

    # CORS - frontend origins allowed
    cors_origins: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # Trusted medical domains for DuckDuckGo search filtering
    trusted_medical_domains: List[str] = [
        "nih.gov",
        "ncbi.nlm.nih.gov",
        "medlineplus.gov",
        "who.int",
        "cdc.gov",
        "mayoclinic.org",
        "clevelandclinic.org",
        "uptodate.com",
        "bmj.com",
    ]

    # Llama server URL (add this)
    llama_server_url: str = "http://127.0.0.1:8080"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def get_settings() -> Settings:
    return Settings()
