#!/usr/bin/env python3
# examples/token_generation_demo.py

"""
Token Generation Demo

Demonstrates how to generate Authorization and User tokens according to the requirements:

1. Authorization (_jwt_token) - Generated using AUTH_SECRET_KEY from .env
2. User token (2 methods):
   - Method 1: FE → BE - FE calls BE to create user token for testing scenarios
   - Method 2: BE → BE - When BE calls BE (e.g. notifier_client calling API)
"""

import asyncio
from datetime import timedelta

from cores.config.service_config import service_config
from cores.depends.authorization import AuthService
from cores.utils.token_generator import TestTokenFactory, TokenGenerator


def demo_authorization_token_generation():
    """Demo: Authorization token generation using AUTH_SECRET_KEY"""
    print("=" * 60)
    print("1. AUTHORIZATION TOKEN GENERATION")
    print("=" * 60)

    print(f"AUTH_SECRET_KEY from .env: {service_config.AUTH_SECRET_KEY}")
    print()

    # Method 1: Using AuthService (existing method)
    print("Method 1: Using AuthService.create_auth_token()")
    auth_token_1 = AuthService.create_auth_token()
    print(f"Generated token: {auth_token_1[:50]}...")
    print()

    # Method 2: Using TokenGenerator utility
    print("Method 2: Using TokenGenerator.create_authorization_token()")
    auth_token_2 = TokenGenerator.create_authorization_token()
    print(f"Generated token: {auth_token_2[:50]}...")
    print()

    # Method 3: With custom payload
    print("Method 3: With custom payload")
    custom_payload = {
        "service_id": "collaborator-service",
        "permissions": ["read", "write"],
    }
    auth_token_3 = TokenGenerator.create_authorization_token(
        payload=custom_payload, expires_delta=timedelta(hours=1)
    )
    print(f"Generated token: {auth_token_3[:50]}...")

    # Verify payload
    payload = TokenGenerator.get_token_payload(auth_token_3)
    print(f"Token payload: {payload}")
    print()


def demo_user_token_method1_fe_to_be():
    """Demo: User token Method 1 - FE → BE"""
    print("=" * 60)
    print("2. USER TOKEN METHOD 1: FE → BE")
    print("=" * 60)

    user_id = 242  # User ID for 'le' (TRỊNH THỊ LỆ)

    # Sync version - for testing scenarios
    print("Sync version (for testing scenarios):")
    user_token = TokenGenerator.create_user_token_method1_fe_to_be(user_id)
    print(f"Generated token: {user_token[:50]}...")

    # Verify payload format: {"id": <user_id>, "exp": <expired_timestamp>}
    payload = TokenGenerator.get_token_payload(user_token)
    print(f"Token payload: {payload}")
    print(f"User ID: {payload['id']}")
    print(f"Expires at: {payload['exp']}")
    print()

    # With custom expiry
    print("With custom expiry (2 hours):")
    user_token_custom = TokenGenerator.create_user_token_method1_fe_to_be(
        user_id=user_id, expires_delta=timedelta(hours=2)
    )
    payload_custom = TokenGenerator.get_token_payload(user_token_custom)
    print(f"Token payload: {payload_custom}")
    print()


async def demo_user_token_method1_async():
    """Demo: User token Method 1 - Async version with SecretKeyManagement"""
    print("Async version (with SecretKeyManagement):")
    user_id = 377  # User ID for 'loi' (NGUYỄN VĂN LỢI)

    try:
        user_token = await TokenGenerator.create_user_token_method1_fe_to_be_async(
            user_id
        )
        print(f"Generated token: {user_token[:50]}...")

        payload = TokenGenerator.get_token_payload(user_token)
        print(f"Token payload: {payload}")
    except Exception as e:
        print(f"Error (expected in test environment): {e}")
    print()


async def demo_user_token_method2_be_to_be():
    """Demo: User token Method 2 - BE → BE"""
    print("=" * 60)
    print("3. USER TOKEN METHOD 2: BE → BE")
    print("=" * 60)

    # Default service ID
    print("Using default service ID:")
    user_token = await TokenGenerator.create_user_token_method2_be_to_be()
    print(f"Generated token: {user_token[:50]}...")

    payload = TokenGenerator.get_token_payload(user_token)
    print(f"Token payload: {payload}")
    print()

    # Custom service ID
    print("Using custom service ID:")
    custom_service_id = "notifier-service"
    user_token_custom = await TokenGenerator.create_user_token_method2_be_to_be(
        service_management_id=custom_service_id
    )
    payload_custom = TokenGenerator.get_token_payload(user_token_custom)
    print(f"Token payload: {payload_custom}")
    print()

    # Using AuthService directly
    print("Using AuthService.create_user_token() directly:")
    auth_service_token = await AuthService.create_user_token(
        service_config.BASE_SERVICE_ID
    )
    print(f"Generated token: {auth_service_token[:50]}...")
    print()


def demo_testing_token_factory():
    """Demo: TestTokenFactory for testing scenarios"""
    print("=" * 60)
    print("4. TEST TOKEN FACTORY FOR TESTING SCENARIOS")
    print("=" * 60)

    user_id = 242

    # Get all test tokens for a user
    test_tokens = TestTokenFactory.get_test_tokens_for_user(user_id)

    for token_type, token in test_tokens.items():
        print(f"{token_type}: {token[:50]}...")

        if token_type != "malformed_token":
            payload = TokenGenerator.get_token_payload(token, verify_signature=False)
            if payload:
                print(f"  Payload: {payload}")
        print()


def demo_token_validation():
    """Demo: Token validation utilities"""
    print("=" * 60)
    print("5. TOKEN VALIDATION UTILITIES")
    print("=" * 60)

    user_id = 259

    # Create valid token
    valid_token = TokenGenerator.create_test_token_for_user(user_id)
    print("Valid token validation:")
    print(f"  Signature valid: {TokenGenerator.validate_token_signature(valid_token)}")
    print(f"  Payload: {TokenGenerator.get_token_payload(valid_token)}")
    print()

    # Create expired token
    expired_token = TokenGenerator.create_expired_token_for_user(user_id)
    print("Expired token validation:")
    print(
        f"  Signature valid: {TokenGenerator.validate_token_signature(expired_token)}"
    )
    print(
        f"  Payload (no verify): {TokenGenerator.get_token_payload(expired_token, verify_signature=False)}"
    )
    print()

    # Create invalid signature token
    invalid_token = TokenGenerator.create_invalid_signature_token(user_id)
    print("Invalid signature token validation:")
    print(
        f"  Signature valid: {TokenGenerator.validate_token_signature(invalid_token)}"
    )
    print(
        f"  Payload (no verify): {TokenGenerator.get_token_payload(invalid_token, verify_signature=False)}"
    )
    print()


def demo_service_token():
    """Demo: Service token for BE→BE communication"""
    print("=" * 60)
    print("6. SERVICE TOKEN FOR BE→BE COMMUNICATION")
    print("=" * 60)

    service_id = "collaborator-service"
    target_service_id = "notifier-service"

    service_token = TokenGenerator.create_service_token(
        service_id=service_id,
        target_service_id=target_service_id,
        expires_delta=timedelta(minutes=30),
    )

    print(f"Generated service token: {service_token[:50]}...")

    payload = TokenGenerator.get_token_payload(service_token)
    print(f"Token payload: {payload}")
    print()


async def main():
    """Main demo function"""
    print("TOKEN GENERATION DEMO")
    print("Based on AUTH_SECRET_KEY from .env file")
    print()

    # 1. Authorization token generation
    demo_authorization_token_generation()

    # 2. User token Method 1: FE → BE
    demo_user_token_method1_fe_to_be()
    await demo_user_token_method1_async()

    # 3. User token Method 2: BE → BE
    await demo_user_token_method2_be_to_be()

    # 4. Testing token factory
    demo_testing_token_factory()

    # 5. Token validation
    demo_token_validation()

    # 6. Service token
    demo_service_token()

    print("=" * 60)
    print("DEMO COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
