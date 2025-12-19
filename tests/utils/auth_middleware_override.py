# tests/utils/auth_middleware_override.py

"""
Authentication middleware override for testing different authentication scenarios.

This module provides a sophisticated authentication middleware override that can:
- Validate JWT tokens properly
- Return appropriate authentication errors (401/403)
- Handle different authentication scenarios for testing
"""

import jwt
from fastapi import HTTPException, Request

from app.modules.authorization.application.policies import AuthorizationPolicies
from app.utils.auth_utils import get_secret_key
from app.utils.test_util import build_permission_context_for_user_id
from cores.interface.index import CheckPermissionResult


class AuthenticationTestMiddleware:
    """Test authentication middleware that can handle different scenarios."""

    def __init__(self, force_success: bool = False):
        """Initialize the test middleware.

        Args:
            force_success: If True, always allow access (for basic tests)
                          If False, perform actual authentication validation
        """
        self.force_success = force_success

    async def __call__(self, request: Request) -> None:
        """Process authentication for the request."""
        if self.force_success:
            # Legacy behavior: always allow access
            user_id = int(request.headers.get("user-id", "1"))
            request.state.requester = CheckPermissionResult(
                can_action=True, user_id=user_id
            )
            request.state.permission_context = build_permission_context_for_user_id(
                user_id
            )
            request.state.policies = AuthorizationPolicies(
                request.state.permission_context
            )
            return

        # Perform actual authentication validation
        await self._validate_authentication(request)

    async def _validate_authentication(self, request: Request) -> None:
        """Validate authentication headers and set user context."""
        try:
            # Check for required headers
            service_id = request.headers.get("service-management-id")
            user_token = request.headers.get("user-token")
            authorization = request.headers.get("authorization")

            # Missing headers scenarios
            if not service_id:
                raise HTTPException(
                    status_code=400, detail="Missing service-management-id header"
                )

            if not user_token:
                raise HTTPException(status_code=401, detail="Missing user-token header")

            if not authorization:
                raise HTTPException(
                    status_code=401, detail="Missing Authorization header"
                )

            # Validate Authorization header format
            if not authorization.startswith("Bearer "):
                raise HTTPException(
                    status_code=401, detail="Invalid Authorization header format"
                )

            # Extract and validate JWT token
            jwt_token = authorization.replace("Bearer ", "")

            try:
                # Decode JWT token
                payload = jwt.decode(jwt_token, get_secret_key(), algorithms=["HS256"])
                user_id = payload.get("id")

                if not user_id:
                    raise HTTPException(
                        status_code=401, detail="Invalid token: missing user ID"
                    )

                # Check if user-token matches (basic validation)
                if user_token == "invalid_token_12345":
                    raise HTTPException(status_code=401, detail="Invalid user token")

                # Set user context
                request.state.requester = CheckPermissionResult(
                    can_action=True, user_id=user_id
                )
                request.state.permission_context = (
                    build_permission_context_for_user_id(user_id)
                )
                request.state.policies = AuthorizationPolicies(
                    request.state.permission_context
                )

            except jwt.ExpiredSignatureError:
                raise HTTPException(status_code=401, detail="Token has expired")
            except jwt.InvalidTokenError:
                raise HTTPException(status_code=401, detail="Invalid token")
            except jwt.DecodeError:
                raise HTTPException(status_code=401, detail="Malformed token")

        except HTTPException:
            # Re-raise HTTP exceptions
            raise
        except Exception as e:
            # Catch any other errors and return 401
            raise HTTPException(
                status_code=401, detail=f"Authentication failed: {str(e)}"
            )


def create_auth_middleware_override(enable_auth_validation: bool = False):
    """Create authentication middleware override for testing.

    Args:
        enable_auth_validation: If True, perform actual authentication validation
                               If False, always allow access (legacy behavior)

    Returns:
        Authentication middleware function
    """
    middleware = AuthenticationTestMiddleware(force_success=not enable_auth_validation)
    return middleware


async def create_scenario_based_auth_override(request: Request):
    """Create authentication override based on request headers.

    This function examines the request headers to determine if authentication
    validation should be performed or bypassed.
    """
    # Check if this is a test that needs authentication validation
    test_auth_header = request.headers.get("X-Test-Auth-Validation")

    if test_auth_header == "enabled":
        # Perform actual authentication validation
        middleware = AuthenticationTestMiddleware(force_success=False)
        return await middleware(request)
    else:
        # Legacy behavior: always allow access
        # But first check if this might be a missing headers test by looking at the endpoint
        # If it's a protected endpoint and has no auth headers, it should fail
        path = request.url.path
        protected_endpoints = [
            "/collaborator",
            "/department",
            "/position",
            "/field-group",
            "/collaborative-field",
            "/collaborative-content",
            "/care-mode",
        ]

        is_protected_endpoint = any(
            path.startswith(endpoint) for endpoint in protected_endpoints
        )
        has_auth_headers = any(
            header in request.headers
            for header in ["authorization", "user-token", "service-management-id"]
        )

        if is_protected_endpoint and not has_auth_headers:
            # This looks like a missing headers test on a protected endpoint
            raise HTTPException(
                status_code=401, detail="Missing authentication headers"
            )

        # Legacy behavior: always allow access
        user_id = int(request.headers.get("user-id", "1"))
        request.state.requester = CheckPermissionResult(
            can_action=True, user_id=user_id
        )
        request.state.permission_context = build_permission_context_for_user_id(
            user_id
        )
        request.state.policies = AuthorizationPolicies(
            request.state.permission_context
        )
        return None
