from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables and local .env files.
    """
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:admin_password_here@db:5432/network_noc",
        description="Administrative database connection URL (owner/admin privileges)."
    )
    DATABASE_URL_RO: str = Field(
        default="postgresql+asyncpg://noc_readonly:readonly_password_here@db:5432/network_noc",
        description="Read-only database connection URL (queries)."
    )
    DATABASE_URL_AUDIT: str = Field(
        default="postgresql+asyncpg://noc_audit:audit_password_here@db:5432/network_noc",
        description="Audit database connection URL (write-only inserts)."
    )
    GEMINI_API_KEY: str = Field(
        default="",
        description="Google Gemini developer API Key."
    )
    OPENAI_API_KEY: str = Field(
        default="",
        description="OpenAI API Key."
    )
    JWT_SECRET: str = Field(
        default="noc_secret_signing_key_default_123",
        description="Secret key for signing corporate SSO session tokens."
    )
    JWT_ALGORITHM: str = Field(
        default="HS256",
        description="JWT decoding algorithm."
    )
    X_API_KEY: str = Field(
        default="noc-dev-secret-key-12345",
        description="Fallback developer API key header verification."
    )
    RATE_LIMIT_PER_MINUTE: int = Field(
        default=10,
        description="Number of queries a single user can perform per minute."
    )
    QUERY_TIMEOUT_SECONDS: float = Field(
        default=5.0,
        description="Database query execution timeout in seconds."
    )
    PORT: int = Field(default=8000)
    HOST: str = Field(default="0.0.0.0")
    ENVIRONMENT: str = Field(default="development")

    class Config:
        env_file = [".env", "../.env"]  # check backend dir first, then project root
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
