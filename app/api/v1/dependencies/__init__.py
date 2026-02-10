#!/usr/bin/env python3
"""
API dependencies.
"""
from app.api.v1.dependencies.auth import get_api_key, get_optional_api_key

__all__ = ["get_api_key", "get_optional_api_key"]

