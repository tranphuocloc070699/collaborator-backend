# app/utils/auth_utils.py

"""
Authentication utilities for token generation and validation.

Provides methods for:
- FE → BE: uses get_secret_key + generate_token with payload { "id": <user_id>, "exp": <expired_timestamp> }
- BE → BE: uses create_user_token for service-to-service communication
"""

import os
import time
from typing import Any

import jwt


def get_secret_key() -> str:
    """Get the AUTH_SECRET_KEY from environment variables.

    Returns:
        The AUTH_SECRET_KEY for JWT token generation
    """
    return os.getenv("AUTH_SECRET_KEY", "625f070d41256f8b")


def generate_token(payload: dict[str, Any]) -> str:
    """Generate JWT token for FE → BE communication.

    Args:
        payload: Token payload containing user info and expiration

    Returns:
        JWT token string

    Example:
        payload = {"id": user_id, "exp": expired_timestamp}
        token = generate_token(payload)
    """
    return jwt.encode(payload, get_secret_key(), algorithm="HS256")


def create_user_token(user_id: int, expires_in_seconds: int = 3600) -> str:
    """Create user token for BE → BE service-to-service communication.

    Args:
        user_id: User ID to include in token
        expires_in_seconds: Token expiration time in seconds (default: 1 hour)

    Returns:
        JWT token string for service-to-service communication
    """
    exp_timestamp = int(time.time()) + expires_in_seconds
    payload = {
        "id": user_id,
        "exp": exp_timestamp,
        "iss": "collaborator-service",  # Issuer for service identification
        "aud": "internal-services",  # Audience for internal services
    }
    return generate_token(payload)


def validate_token(token: str) -> dict[str, Any]:
    """Validate and decode JWT token.

    Args:
        token: JWT token string to validate

    Returns:
        Decoded token payload

    Raises:
        jwt.InvalidTokenError: If token is invalid or expired
    """
    # Decode without audience validation to handle both FE and BE tokens
    return jwt.decode(
        token, get_secret_key(), algorithms=["HS256"], options={"verify_aud": False}
    )


def create_test_token(user_id: int, expired: bool = False) -> str:
    """Create test token for testing purposes.

    Args:
        user_id: User ID to include in token
        expired: Whether to create an expired token

    Returns:
        JWT token string for testing
    """
    if expired:
        # Create token that expired 1 hour ago
        exp_timestamp = int(time.time()) - 3600
    else:
        # Create token that expires in 24 hours
        exp_timestamp = int(time.time()) + 86400

    payload = {"id": user_id, "exp": exp_timestamp}
    return generate_token(payload)


def create_malformed_token() -> str:
    """Create a malformed token for testing invalid token scenarios.

    Returns:
        Malformed JWT token string
    """
    return "malformed.jwt.token.here"


def create_invalid_signature_token(user_id: int) -> str:
    """Create token with invalid signature for testing.

    Args:
        user_id: User ID to include in token

    Returns:
        JWT token with invalid signature
    """
    payload = {"id": user_id, "exp": int(time.time()) + 3600}
    # Use wrong secret key to create invalid signature
    return jwt.encode(payload, "wrong_secret_key", algorithm="HS256")
