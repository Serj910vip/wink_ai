from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""

    APP_NAME: str = "Screenplay Age Rating Analyzer"
    APP_VERSION: str = "1.0.0"

    # API settings
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # File processing settings
    MAX_FILE_SIZE_MB: int = 50
    MAX_PAGES: int = 120
    PROCESSING_TIMEOUT_SECONDS: int = 300  # 5 minutes

    # Upload settings
    UPLOAD_DIR: str = "uploads"

    # Model settings
    MODEL_NAME: str = "cointegrated/rubert-tiny2"
    DEVICE: str = "cuda"  # or "cpu"
    MAX_LENGTH: int = 512

    # Supported formats
    SUPPORTED_FORMATS: List[str] = [".pdf", ".docx"]

    # Encoding support
    SUPPORTED_ENCODINGS: List[str] = [
        "utf-8", "utf-16", "cp1251", "windows-1251",
        "koi8-r", "iso-8859-5", "mac-roman", "ascii"
    ]

    DATABASE: str = "wink_ai.db"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
