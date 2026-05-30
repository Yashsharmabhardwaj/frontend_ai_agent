from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    # Application settings
    APP_NAME: str = "F1 Ultra Luxury"
    """Name of the application displayed in API docs."""
    
    DEBUG: bool = False
    """Enable debug mode with detailed error messages."""
    
    ENVIRONMENT: str = "production"
    """Environment: development, staging, production."""
    
    SECRET_KEY: str
    """JWT secret key for token generation. MUST be changed in production."""
    
    BACKEND_CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"
    """Comma-separated list of allowed CORS origins."""
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from string."""
        return [origin.strip() for origin in self.BACKEND_CORS_ORIGINS.split(",")]
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://f1user:f1pass@localhost:5432/f1ultra"
    """Async PostgreSQL connection string."""
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    """Redis connection URL for caching and pub/sub."""
    
    # AWS S3 File Storage
    AWS_ACCESS_KEY_ID: Optional[str] = None
    """AWS access key for S3 file uploads."""
    
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    """AWS secret key for S3 file uploads."""
    
    AWS_BUCKET_NAME: str = "f1ultra-assets"
    """S3 bucket name for file storage."""
    
    AWS_REGION: str = "us-east-1"
    """AWS region for S3 bucket."""
    
    AWS_ENDPOINT_URL: Optional[str] = None
    """Custom S3 endpoint URL (for MinIO, etc.)."""
    
    # JWT Settings
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    """Access token lifetime in minutes."""
    
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    """Refresh token lifetime in days."""
    
    ALGORITHM: str = "HS256"
    """JWT signing algorithm."""
    
    @property
    def sync_database_url(self) -> str:
        """Convert async URL to sync for Alembic."""
        return self.DATABASE_URL.replace("+asyncpg", "")


settings = Settings()
