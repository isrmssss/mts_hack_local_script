from pydantic_settings import BaseSettings
from typing import Optional
import os


class Config(BaseSettings):
    # Ollama settings
    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:3b-instruct-q4_K_M"
    OLLAMA_NUM_CTX: int = 4096
    OLLAMA_NUM_PREDICT: int = 256
    LLM_TEMPERATURE: float = 0.7
    LLM_TOP_P: float = 0.9
    LLM_TOP_K: int = 40

    # Embeddings settings
    EMBEDDINGS_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDINGS_BATCH_SIZE: int = 100

    # ChromaDB settings
    CHROMA_PERSIST_DIR: str = "data/chromadb"

    # RAG settings
    RAG_TOP_K: int = 3
    RAG_MIN_SCORE: float = 0.3

    # Database settings
    DATABASE_PATH: str = "data/localscript.db"
    
    # Project settings
    PROJECT_PATH: str = "."
    PROJECT_BASE_PATH: str = "projects"

    # Pipeline settings
    PIPELINE_LEVEL: str = "full"
    PLAN_MAX_CLARIFICATIONS: int = 3
    BUILD_MAX_RETRIES: int = 2
    REVIEW_ENABLED: bool = True
    AUTO_UPDATE_LOCAL_MD: bool = False

    # Security settings
    MAX_PROMPT_LENGTH: int = 5000
    RATE_LIMIT: int = 10
    CODE_EXECUTION_TIMEOUT: int = 1
    VRAM_THRESHOLD_WARN: float = 7.5
    VRAM_THRESHOLD_CRITICAL: float = 8.0

    # Logging settings
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    class Config:
        env_file = "config/app.env"
        env_file_encoding = "utf-8"
        extra = "ignore"


_config = None


def get_config() -> Config:
    global _config
    if _config is None:
        _config = Config()
    return _config


config = get_config()