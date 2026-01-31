"""Production environment configuration."""

from pydantic_settings import BaseSettings


class ProductionSettings(BaseSettings):
    """Production environment settings."""

    # Application
    APP_NAME: str = "BIA Acquisition Agent"
    ENVIRONMENT: str = "production"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # API
    API_V1_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = False

    # CORS
    FRONTEND_URL: str
    ALLOWED_ORIGINS: list[str]

    # Database
    DATABASE_URL: str
    MONGODB_URI: str

    # Redis
    REDIS_URL: str

    # Anthropic
    ANTHROPIC_API_KEY: str
    ANTHROPIC_MODEL: str = "claude-3-5-sonnet-20241022"
    ANTHROPIC_MAX_TOKENS: int = 4096
    ANTHROPIC_TEMPERATURE: float = 0.7

    # Pinecone
    PINECONE_API_KEY: str
    PINECONE_ENVIRONMENT: str
    PINECONE_INDEX_NAME: str = "bia-acquisitions-prod"
    PINECONE_DIMENSION: int = 1536
    PINECONE_METRIC: str = "cosine"

    # AWS
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = "bia-acquisition-documents-prod"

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
    AGENT_TIMEOUT: int = 300

    # File Paths
    DATA_DIR: str = "/app/data"
    RAW_DATA_DIR: str = "/app/data/raw"
    PROCESSED_DATA_DIR: str = "/app/data/processed"
    TEMPLATES_DIR: str = "/app/data/templates"
    EMBEDDINGS_DIR: str = "/app/data/embeddings"

    # Security
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = ProductionSettings()
