#!/usr/bin/env python3
"""
Application configuration using Pydantic settings.
"""
from typing import Any, Dict, List, Optional, Union
from pydantic import AnyHttpUrl, Field, validator
from pydantic_settings import BaseSettings
from pathlib import Path
import secrets

class Settings(BaseSettings):
    # Project Info
    PROJECT_NAME: str = "PaddleOCR API Service"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "FastAPI service for GPU-accelerated OCR processing using PaddleOCR"
    API_V1_STR: str = "/api/v1"

    # Security
    SECRET_KEY: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    API_KEYS: List[str] = Field(default_factory=list)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    JWT_ALGORITHM: str = "HS256"

    # PaddleOCR Configuration
    OCR_LANGUAGE: str = "es"  # Language for OCR (en, es, fr, de, etc.)
    OCR_DEVICE: str = "cuda"  # cuda or cpu
    OCR_USE_ANGLE_CLS: bool = True  # Enable text orientation detection
    OCR_USE_GPU: bool = True  # Use GPU acceleration
    OCR_DET_MODEL: Optional[str] = None  # Custom detection model path
    OCR_REC_MODEL: Optional[str] = None  # Custom recognition model path

    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 6951
    WORKERS: int = 2
    RELOAD: bool = False
    ROOT_PATH: str = ""  # Set to /aiocr when behind nginx proxy

    # CORS
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    LOGS_DIR: Path = BASE_DIR / "logs"
    OCR_UPLOADS_DIR: Path = BASE_DIR / "ocr_uploads"
    OCR_TEMP_DIR: Path = BASE_DIR / "ocr_temp"
    OCR_RESULTS_DIR: Path = BASE_DIR / "ocr_results"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "paddleocr_api.log"

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 30  # Lower for GPU-intensive OCR operations
    RATE_LIMIT_PERIOD: int = 60  # seconds

    # File Upload
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_UPLOAD_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".pdf", ".webp"]

    # OCR Processing
    OCR_DPI: int = 300  # DPI for PDF conversion
    OCR_ENABLE_PDF_TEXT_EXTRACTION: bool = True  # Extract text from searchable PDFs first

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create directories if they don't exist
        self.LOGS_DIR.mkdir(exist_ok=True)
        self.OCR_UPLOADS_DIR.mkdir(exist_ok=True)
        self.OCR_TEMP_DIR.mkdir(exist_ok=True)
        self.OCR_RESULTS_DIR.mkdir(exist_ok=True)

# Create settings instance
settings = Settings()
