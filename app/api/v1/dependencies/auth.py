#!/usr/bin/env python3
"""
Authentication dependencies for API endpoints.
"""
from typing import Optional
from fastapi import HTTPException, Depends, status, Query
from fastapi.security import APIKeyHeader
from logzero import logger

from app.core.config_loader import config_loader

# API Key header
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def get_api_key(
    api_key_header_value: Optional[str] = Depends(api_key_header),
    api_key_query: Optional[str] = Query(None, alias="api_key")
) -> str:
    """
    Validate API key from header or query parameter.
    """
    api_key = api_key_header_value or api_key_query

    if not api_key:
        logger.warning("API key missing in request")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    if api_key not in config_loader.api_keys:
        logger.warning(f"Invalid API key attempt: {api_key[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    return api_key

# Optional API key validation (for endpoints that can work with or without auth)
def get_optional_api_key(api_key: Optional[str] = Depends(api_key_header)) -> Optional[str]:
    """
    Optional API key validation.
    """
    if api_key and api_key in config_loader.api_keys:
        return api_key
    return None

