# tests/test_token_generation.py

"""
Test Token Generation Functionality

Test suite để verify token generation functionality hoạt động đúng theo requirements:
1. Authorization (_jwt_token) generated using AUTH_SECRET_KEY from .env
2. User token với 2 methods: FE→BE và BE→BE

Requirements: Token generation rules theo specification
"""

from datetime import datetime, timedelta

import pytest

from cores.config.service_config import service_config
from cores.depends.authorization import AuthService, TokenService
from cores.utils.token_generator import TestTokenFactory, TokenGenerator


class TestAuthorizationTokenGeneration:
    """Test cases cho Authorization token generation sử dụng AUTH_SECRET_KEY"""

    def test_create_auth_token_with_auth_secret_key(self):
        """Test tạo auth token sử dụng AUTH_SECRET_KEY từ .env

        Verify rằng token được tạo với AUTH_SECRET_KEY và có thể decode được
        """
        # Tạo auth token
        auth_token = AuthService.create_auth_token(
            service_config.AUTH_SECRET_KEY
        )

        # Verify token không rỗng
        assert auth_token is not None
        assert len(auth_token) > 0
        assert isinstance(auth_token, str)

        # Verify token có thể decode được với AUTH_SECRET_KEY
        decoded_payload = TokenService.decode_token(
            auth_token, service_config.AUTH_SECRET_KEY, verify_exp=False
        )

        # Verify payload structure
        assert isinstance(decoded_payload, dict)
        assert "exp" in decoded_payload  # Expiration time should be present

    def test_create_auth_token_with_custom_secret(self):
        """Test tạo auth token với custom secret key"""
        custom_secret = "custom_test_secret_key"

        # Tạo auth token với custom secret
        auth_token = AuthService.create_auth_token(custom_secret)

        # Verify token có thể decode được với custom secret
        decoded_payload = TokenService.decode_token(
            auth_token, custom_secret, verify_exp=False
        )

        assert isinstance(decoded_payload, dict)
        assert "exp" in decoded_payload

    def test_authorization_token_using_token_generator(self):
        """Test tạo authorization token sử dụng TokenGenerator utility"""
        # Tạo authorization token
        auth_token = TokenGenerator.create_authorization_token()

        # Verify token structure
        assert auth_token is not None
        assert len(auth_token) > 0

        # Verify có thể decode với AUTH_SECRET_KEY
        payload = TokenGenerator.get_token_payload(auth_token)
        assert payload is not None
        assert "exp" in payload

    def test_authorization_token_with_custom_payload(self):
        """Test tạo authorization token với custom payload"""
        custom_payload = {
            "service_id": "test-service",
            "permissions": ["read", "write"],
        }

        auth_token = TokenGenerator.create_authorization_token(
            payload=custom_payload, expires_delta=timedelta(minutes=30)
        )

        # Verify payload được encode đúng
        decoded_payload = TokenGenerator.get_token_payload(auth_token)
        assert decoded_payload is not None
        assert decoded_payload["service_id"] == "test-service"
        assert decoded_payload["permissions"] == ["read", "write"]


class TestUserTokenMethod1FeToBe:
    """Test cases cho User token Method 1: FE → BE"""

    def test_create_user_token_method1_sync(self):
        """Test tạo user token Method 1 (sync version) với user_id và exp"""
        user_id = 242

        # Tạo user token
        user_token = TokenGenerator.create_user_token_method1_fe_to_be(user_id)

        # Verify token structure
        assert user_token is not None
        assert len(user_token) > 0

        # Verify payload có đúng format: {"id": <user_id>, "exp": <expired_timestamp>}
        payload = TokenGenerator.get_token_payload(user_token, verify_exp=False)
        assert payload is not None
        assert payload["id"] == user_id
        assert "exp" in payload

        # Verify exp timestamp là trong tương lai
        exp_timestamp = payload["exp"]
        current_timestamp = datetime.now().timestamp()
        assert exp_timestamp > current_timestamp

    def test_create_user_token_method1_with_custom_expiry(self):
        """Test tạo user token với custom expiry time"""
        user_id = 377
        expires_delta = timedelta(hours=2)

        user_token = TokenGenerator.create_user_token_method1_fe_to_be(
            user_id=user_id, expires_delta=expires_delta
        )

        payload = TokenGenerator.get_token_payload(user_token, verify_exp=False)
        assert payload is not None
        assert payload["id"] == user_id

        # Verify expiry time khoảng 2 giờ từ bây giờ
        exp_timestamp = payload["exp"]
        expected_exp = datetime.now() + expires_delta
        # Allow 60 seconds tolerance
        assert abs(exp_timestamp - expected_exp.timestamp()) < 60

    def test_create_user_token_method1_with_custom_secret(self):
        """Test tạo user token với custom secret key"""
        user_id = 259
        custom_secret = "custom_user_secret_key"

        user_token = TokenGenerator.create_user_token_method1_fe_to_be(
            user_id=user_id, secret_key=custom_secret
        )

        # Verify token có thể decode với custom secret
        payload = TokenService.decode_token(user_token, custom_secret, verify_exp=False)
        assert payload["id"] == user_id

    @pytest.mark.asyncio
    async def test_create_user_token_method1_async(self):
        """Test tạo user token Method 1 (async version) với SecretKeyManagement"""
        user_id = 242

        # Tạo user token async (sẽ fallback to AUTH_SECRET_KEY nếu service không available)
        user_token = await TokenGenerator.create_user_token_method1_fe_to_be_async(
            user_id
        )

        # Verify token structure
        assert user_token is not None
        assert len(user_token) > 0

        # Verify payload
        payload = TokenGenerator.get_token_payload(user_token, verify_exp=False)
        assert payload is not None
        assert payload["id"] == user_id


class TestUserTokenMethod2BeToBe:
    """Test cases cho User token Method 2: BE → BE"""

    @pytest.mark.asyncio
    async def test_create_user_token_method2_be_to_be(self):
        """Test tạo user token Method 2 cho BE→BE communication"""
        # Tạo user token cho BE→BE
        user_token = await TokenGenerator.create_user_token_method2_be_to_be()

        # Verify token structure
        assert user_token is not None
        assert len(user_token) > 0

        # Verify payload chứa service_management_id
        payload = TokenGenerator.get_token_payload(user_token, verify_exp=False)
        assert payload is not None
        assert "service_management_id" in payload

    @pytest.mark.asyncio
    async def test_create_user_token_method2_with_custom_service_id(self):
        """Test tạo user token Method 2 với custom service ID"""
        custom_service_id = "custom-test-service"

        user_token = await TokenGenerator.create_user_token_method2_be_to_be(
            service_management_id=custom_service_id
        )

        payload = TokenGenerator.get_token_payload(user_token, verify_exp=False)
        assert payload is not None
        assert payload["service_management_id"] == custom_service_id

    @pytest.mark.asyncio
    async def test_auth_service_create_user_token(self):
        """Test AuthService.create_user_token method"""
        service_id = service_config.BASE_SERVICE_ID

        # Test AuthService method
        user_token = await AuthService.create_user_token(
            service_id, service_config.AUTH_SECRET_KEY
        )

        assert user_token is not None
        assert len(user_token) > 0

        # Verify có thể decode được
        payload = TokenGenerator.get_token_payload(user_token, verify_exp=False)
        assert payload is not None


class TestTokenValidationAndUtilities:
    """Test cases cho token validation và utility functions"""

    def test_validate_token_signature_valid(self):
        """Test validate token signature với valid token"""
        user_id = 242
        token = TokenGenerator.create_test_token_for_user(user_id)

        # Validate với đúng secret key
        is_valid = TokenGenerator.validate_token_signature(token)
        assert is_valid is True

    def test_validate_token_signature_invalid(self):
        """Test validate token signature với invalid token"""
        invalid_token = "invalid.jwt.token"

        # Validate với invalid token
        is_valid = TokenGenerator.validate_token_signature(invalid_token)
        assert is_valid is False

    def test_get_token_payload_with_verification(self):
        """Test lấy payload từ token với signature verification"""
        user_id = 377
        token = TokenGenerator.create_test_token_for_user(user_id)

        # Get payload với verification
        payload = TokenGenerator.get_token_payload(
            token, verify_signature=True, verify_exp=False
        )
        assert payload is not None
        assert payload["id"] == user_id

    def test_get_token_payload_without_verification(self):
        """Test lấy payload từ token không verify signature"""
        user_id = 259
        # Tạo token với wrong secret để test
        wrong_secret_token = TokenGenerator.create_invalid_signature_token(user_id)

        # Get payload không verify signature
        payload = TokenGenerator.get_token_payload(
            wrong_secret_token, verify_signature=False
        )
        assert payload is not None
        assert payload["id"] == user_id

    def test_create_service_token(self):
        """Test tạo service token cho BE→BE communication"""
        service_id = "test-service"
        target_service_id = "target-service"

        service_token = TokenGenerator.create_service_token(
            service_id=service_id, target_service_id=target_service_id
        )

        payload = TokenGenerator.get_token_payload(service_token, verify_exp=False)
        assert payload is not None
        assert payload["service_id"] == service_id
        assert payload["target_service_id"] == target_service_id


class TestTokenFactoryForTesting:
    """Test cases cho TestTokenFactory - factory cho testing scenarios"""

    def test_create_valid_user_token(self):
        """Test tạo valid user token cho testing"""
        token = TestTokenFactory.create_valid_user_token(user_id=242)

        assert token is not None
        payload = TokenGenerator.get_token_payload(token, verify_exp=False)
        assert payload is not None
        assert payload["id"] == 242

    def test_create_expired_user_token(self):
        """Test tạo expired user token cho testing"""
        token = TestTokenFactory.create_expired_user_token(user_id=377)

        assert token is not None
        # Token should be expired, so verification should fail
        payload = TokenGenerator.get_token_payload(token, verify_signature=False)
        assert payload is not None
        assert payload["id"] == 377

        # Verify token is actually expired
        exp_timestamp = payload["exp"]
        current_timestamp = datetime.now().timestamp()
        assert exp_timestamp < current_timestamp

    def test_create_invalid_signature_token(self):
        """Test tạo token với invalid signature cho testing"""
        token = TestTokenFactory.create_invalid_signature_token(user_id=259)

        assert token is not None
        # Should fail signature validation
        is_valid = TokenGenerator.validate_token_signature(token)
        assert is_valid is False

        # But payload should be readable without verification
        payload = TokenGenerator.get_token_payload(token, verify_signature=False)
        assert payload is not None
        assert payload["id"] == 259

    def test_create_malformed_token(self):
        """Test tạo malformed token cho testing"""
        token = TestTokenFactory.create_malformed_token()

        assert token == "malformed.jwt.token.here"

        # Should fail all validations
        is_valid = TokenGenerator.validate_token_signature(token)
        assert is_valid is False

        payload = TokenGenerator.get_token_payload(token)
        assert payload is None

    def test_get_test_tokens_for_user(self):
        """Test lấy tất cả test tokens cho user"""
        user_id = 242
        tokens = TestTokenFactory.get_test_tokens_for_user(user_id)

        # Verify all token types are present
        expected_keys = [
            "valid_token",
            "expired_token",
            "invalid_signature_token",
            "malformed_token",
            "authorization_token",
            "service_token",
        ]

        for key in expected_keys:
            assert key in tokens
            assert tokens[key] is not None
            assert len(tokens[key]) > 0

    @pytest.mark.asyncio
    async def test_create_be_to_be_user_token(self):
        """Test tạo BE→BE user token cho testing"""
        token = await TestTokenFactory.create_be_to_be_user_token()

        assert token is not None
        payload = TokenGenerator.get_token_payload(token, verify_exp=False)
        assert payload is not None
        assert "service_management_id" in payload


class TestTokenIntegrationWithAuthService:
    """Integration tests với existing AuthService"""

    def test_auth_service_create_auth_token_integration(self):
        """Test integration với AuthService.create_auth_token"""
        # Test với default AUTH_SECRET_KEY
        token1 = AuthService.create_auth_token(service_config.AUTH_SECRET_KEY)

        # Test với custom secret
        custom_secret = "test_custom_secret"
        token2 = AuthService.create_auth_token(custom_secret)

        # Both tokens should be valid but different
        assert token1 != token2
        assert len(token1) > 0
        assert len(token2) > 0

        # Verify decoding với đúng secrets
        payload1 = TokenService.decode_token(
            token1, service_config.AUTH_SECRET_KEY, verify_exp=False
        )
        payload2 = TokenService.decode_token(token2, custom_secret, verify_exp=False)

        assert payload1 is not None
        assert payload2 is not None

    def test_token_service_integration(self):
        """Test integration với TokenService methods"""
        user_id = 242
        payload = {"id": user_id, "role": "test"}

        # Generate token
        token = TokenService.generate_token(
            data=payload,
            secret_key=service_config.AUTH_SECRET_KEY,
            expires_delta=timedelta(minutes=30),
        )

        # Decode token
        decoded_payload = TokenService.decode_token(
            token=token, secret_key=service_config.AUTH_SECRET_KEY, verify_exp=True
        )

        assert decoded_payload["id"] == user_id
        assert decoded_payload["role"] == "test"
        assert "exp" in decoded_payload

    def test_config_auth_secret_key_loaded(self):
        """Test rằng AUTH_SECRET_KEY được load từ .env"""
        # Verify AUTH_SECRET_KEY có giá trị từ .env
        assert service_config.AUTH_SECRET_KEY is not None
        assert len(service_config.AUTH_SECRET_KEY) > 0
        assert service_config.AUTH_SECRET_KEY == "625f070d41256f8b"  # Value from .env
