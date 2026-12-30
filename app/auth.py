"""API key authentication dependency."""

import os
import secrets
import logging

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader


# Importing the configuration module loads the project .env before requests.
import app.config  # noqa: F401

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)
logger = logging.getLogger(__name__)


def require_api_key(api_key: str | None = Security(API_KEY_HEADER)) -> None:
    """Validate the supplied API key against the configured environment value."""
    expected_key = os.getenv("API_KEY")
    if not expected_key:
        logger.error("API authentication requested but no API key is configured")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API authentication is not configured",
        )
    if api_key is None or not secrets.compare_digest(api_key, expected_key):
        logger.warning("Rejected request with missing or incorrect API key")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
