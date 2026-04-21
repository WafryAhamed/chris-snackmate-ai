from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "snackmate"
    DB_USER: str = "snackmate_user"
    DB_PASSWORD: str = "snackmate_pass"
    
    # Ollama (local LLM)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"
    
    # Groq (cloud LLM, optional)
    USE_GROQ: bool = False
    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama3-8b-8192"
    
    class Config:
        env_file = "../.env"
        env_file_encoding = "utf-8"

settings = Settings()
