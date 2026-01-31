"""Development environment configuration."""

import os
from typing import Optional

from pydantic_settings import BaseSettings


class DevelopmentSettings(BaseSettings):
    """Development environment settings."""

    # Application
    APP_NAME: str = "BIA Acquisition Agent"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"

    # API
    API_V1_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = True

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
    ]

    # Database
    DATABASE_URL: str = "postgresql://bia_user:password@localhost:5432/bia_acquisitions"
    MONGODB_URI: str = "mongodb://localhost:27017/bia_acquisitions"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Anthropic
    ANTHROPIC_API_KEY: str
    ANTHROPIC_MODEL: str = "claude-3-haiku-20240307"
    ANTHROPIC_MAX_TOKENS: int = 4096
    ANTHROPIC_TEMPERATURE: float = 0.7

    # Pinecone
    PINECONE_API_KEY: str
    PINECONE_ENVIRONMENT: str = "us-east-1"
    PINECONE_INDEX_NAME: str = "bia-acquisitions"
    PINECONE_DIMENSION: int = 384  # all-MiniLM-L6-v2 dimension
    PINECONE_METRIC: str = "cosine"

    # AWS
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = "bia-acquisition-documents-dev"

    # Document Processing
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    MAX_UPLOAD_SIZE: int = 52428800  # 50MB
    SUPPORTED_EXTENSIONS: list[str] = [
        ".pdf", ".docx", ".doc", ".xlsx", ".xls",
        ".pptx", ".ppt", ".txt", ".md"
    ]

    # RAG Configuration
    RAG_TOP_K: int = 5
    RAG_SIMILARITY_THRESHOLD: float = 0.7

    # Agent Configuration
    MAX_AGENT_ITERATIONS: int = 10
    AGENT_TIMEOUT: int = 300  # seconds

    # File Paths
    DATA_DIR: str = "data"
    RAW_DATA_DIR: str = "data/raw"
    PROCESSED_DATA_DIR: str = "data/processed"
    TEMPLATES_DIR: str = "data/templates"
    EMBEDDINGS_DIR: str = "data/embeddings"

    # Security
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ALGORITHM: str = "HS256"

    class Config:
        import os
        from pathlib import Path
        # Find .env file in project root (parent of backend directory)
        env_file = str(Path(__file__).parent.parent.parent / ".env")
        case_sensitive = True


# Instantiate settings
settings = DevelopmentSettings()
