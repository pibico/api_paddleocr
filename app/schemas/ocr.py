#!/usr/bin/env python3
"""
OCR-related Pydantic schemas.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class OCRBox(BaseModel):
    """Bounding box coordinates for detected text."""
    coordinates: List[List[float]] = Field(..., description="4-point polygon coordinates [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]")


class OCRLine(BaseModel):
    """Single line of OCR text with confidence score."""
    text: str = Field(..., description="Recognized text")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    box: Optional[OCRBox] = Field(None, description="Bounding box coordinates")


class OCRPageResult(BaseModel):
    """OCR results for a single page."""
    page: int = Field(..., description="Page number (1-indexed)")
    text_lines: List[OCRLine] = Field(..., description="List of detected text lines")
    full_text: str = Field(..., description="Combined text from all lines")


class PDFTextPage(BaseModel):
    """Extracted text from a PDF page."""
    page: int = Field(..., description="Page number (1-indexed)")
    text: str = Field(..., description="Extracted text")


class OCRRequest(BaseModel):
    """OCR processing request."""
    language: Optional[str] = Field(None, description="OCR language code (auto-detect if not provided)")
    enable_pdf_text_extraction: bool = Field(True, description="Extract text from searchable PDFs first")
    return_boxes: bool = Field(True, description="Include bounding box coordinates in response")
    dpi: Optional[int] = Field(None, description="DPI for PDF conversion (default from config)")


class OCRResponse(BaseModel):
    """OCR processing response."""
    success: bool = Field(..., description="Whether OCR was successful")
    filename: str = Field(..., description="Original filename")
    file_type: str = Field(..., description="File type (image or pdf)")
    total_pages: int = Field(..., description="Total number of pages processed")
    ocr_results: List[OCRPageResult] = Field(..., description="OCR results per page")
    pdf_text_content: Optional[List[PDFTextPage]] = Field(None, description="Direct text extraction from PDF (if available)")
    pdf_result_base64: Optional[str] = Field(None, description="Base64-encoded annotated PDF result")
    processing_time: float = Field(..., description="Total processing time in seconds")
    language_detected: Optional[str] = Field(None, description="Detected language")


class ErrorResponse(BaseModel):
    """Error response."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    status_code: int = Field(..., description="HTTP status code")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="Service version")
    gpu_available: bool = Field(..., description="Whether GPU is available")
    ocr_ready: bool = Field(..., description="Whether OCR service is ready")
    language: str = Field(..., description="Configured OCR language")


# Legacy format schemas for backward compatibility
class LegacyOCRResult(BaseModel):
    """Legacy OCR result format (raw PaddleOCR output)."""
    page: int = Field(..., description="Page number (1-indexed)")
    text: Any = Field(..., description="Raw OCR output from PaddleOCR")


class LegacyTextResult(BaseModel):
    """Legacy text result format (extracted text lines)."""
    page: int = Field(..., description="Page number (1-indexed)")
    text: List[str] = Field(..., description="List of text lines")


class LegacyOCRResponse(BaseModel):
    """Legacy OCR response format for backward compatibility with old api_paddleocr_test.py script."""
    ocr_results: List[LegacyOCRResult] = Field(..., description="Raw OCR results per page")
    text_results: List[LegacyTextResult] = Field(..., description="Extracted text lines per page")
    pdf_result_base64: Optional[str] = Field(None, description="Base64-encoded annotated PDF result")
    pdf_content: Optional[List[PDFTextPage]] = Field(None, description="Direct text extraction from PDF (if available)")
