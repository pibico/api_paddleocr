#!/usr/bin/env python3
"""
API router aggregation.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import health, ocr

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    ocr.router,
    tags=["OCR"]
)

api_router.include_router(
    health.router,
    tags=["Health"]
)
