#!/usr/bin/env python3
"""
Health check endpoint.
"""
from fastapi import APIRouter
from logzero import logger

from app.schemas import HealthResponse
from app.services import ocr_service
from app.core.config import settings
from app.core.config_loader import config_loader

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Check service health and readiness"
)
async def health_check():
    """
    Health check endpoint.
    
    Returns service status, version, and GPU availability.
    """
    return HealthResponse(
        status="healthy" if ocr_service.is_ready() else "initializing",
        version=settings.VERSION,
        gpu_available=ocr_service.is_gpu_available(),
        ocr_ready=ocr_service.is_ready(),
        language=config_loader.ocr_language
    )
