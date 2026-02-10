#!/usr/bin/env python3
"""
Configuration loader from .config.ini file.
"""
import os
import configparser
from pathlib import Path
from typing import List, Optional

class ConfigLoader:
    def __init__(self):
        self.config = configparser.ConfigParser()
        self.base_dir = Path(__file__).resolve().parent.parent.parent
        self.config_path = self.base_dir / ".config" / ".config.ini"

        if self.config_path.exists():
            self.config.read(self.config_path)
        else:
            raise FileNotFoundError(f"Config file not found at {self.config_path}")

    @property
    def api_keys(self) -> List[str]:
        """Get list of valid API keys."""
        keys_str = self.config.get('paddleocr', 'api_keys', fallback='')
        return [key.strip() for key in keys_str.split(',') if key.strip()]

    @property
    def ocr_language(self) -> str:
        """Get OCR language (en, es, fr, de, etc.)."""
        return self.config.get('paddleocr', 'language', fallback='es')

    @property
    def device(self) -> str:
        """Get device for inference (cuda, cpu)."""
        return self.config.get('paddleocr', 'device', fallback='cuda')

    @property
    def use_gpu(self) -> bool:
        """Check if GPU is enabled."""
        return self.config.getboolean('paddleocr', 'use_gpu', fallback=True)

    @property
    def use_angle_cls(self) -> bool:
        """Check if angle classification is enabled."""
        return self.config.getboolean('paddleocr', 'use_angle_cls', fallback=True)

    @property
    def max_file_size(self) -> int:
        """Get max file size in bytes."""
        return self.config.getint('paddleocr', 'max_file_size', fallback=50*1024*1024)  # 50MB default

    @property
    def ocr_dpi(self) -> int:
        """Get DPI for PDF conversion."""
        return self.config.getint('paddleocr', 'ocr_dpi', fallback=300)

    @property
    def enable_pdf_text_extraction(self) -> bool:
        """Check if PDF text extraction is enabled."""
        return self.config.getboolean('paddleocr', 'enable_pdf_text_extraction', fallback=True)

    @property
    def jwt_secret_key(self) -> str:
        """Get JWT secret key."""
        return self.config.get('authentication', 'jwt_secret_key', fallback='')

    @property
    def access_token_expire_minutes(self) -> int:
        """Get access token expiration in minutes."""
        return self.config.getint('authentication', 'access_token_expire_minutes', fallback=11520)

    @property
    def registration_enabled(self) -> bool:
        """Check if user registration is enabled."""
        return self.config.getboolean('authentication', 'registration_enabled', fallback=False)

# Create global config loader instance
config_loader = ConfigLoader()
