#!/usr/bin/env python3
"""
Pydantic schemas.
"""
from app.schemas.ocr import (
    OCRBox,
    OCRLine,
    OCRPageResult,
    PDFTextPage,
    OCRRequest,
    OCRResponse,
    ErrorResponse,
    HealthResponse,
    LegacyOCRResult,
    LegacyTextResult,
    LegacyOCRResponse
)

__all__ = [
    "OCRBox",
    "OCRLine",
    "OCRPageResult",
    "PDFTextPage",
    "OCRRequest",
    "OCRResponse",
    "ErrorResponse",
    "HealthResponse",
    "LegacyOCRResult",
    "LegacyTextResult",
    "LegacyOCRResponse"
]
