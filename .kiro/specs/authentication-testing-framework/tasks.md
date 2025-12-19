# Implementation Plan

- [x] 1. Implement core authentication testing components

  - Create UserContext dataclass with authentication headers generation
  - Implement AuthHeadersBuilder using builder pattern for flexible header construction
  - Create AuthenticatedTestClient wrapper for AsyncClient with automatic auth headers
  - _Requirements: 2.1, 2.2_

- [x] 2. Enhance existing test utilities with authentication support

  - Update TestAuthUtils class with user context creation methods
  - Add authentication helper functions to existing test_util.py
  - Create mapping between existing UserToken enum and new UserContext objects
  - _Requirements: 2.1, 2.3_

- [x] 3. Implement authentication test scenarios and assertions

  - Create AuthTestScenario enum for different authentication test cases
  - Implement AuthTestAssertions class with helper methods for common assertions
  - Add error handling utilities for authentication-related HTTP errors
  - _Requirements: 3.1, 3.2, 3.3_

- [x] 4. Create enhanced test fixtures for authentication

  - Update conftest.py with new authentication-aware fixtures
  - Create authenticated_client fixture that uses AuthenticatedTestClient
  - Ensure backward compatibility with existing client_with_user fixture
  - _Requirements: 5.1, 5.2, 5.3_

- [x] 5. Fix specific import2 endpoint authentication issue

  - Create test case that reproduces the 403 Forbidden error for TRỊNH THỊ LỆ user
  - Implement proper authentication headers for the import2 endpoint test
  - Verify that user with correct permissions can access the endpoint successfully
  - _Requirements: 1.1, 1.2, 1.3_

- [x] 6. Implement comprehensive authentication test suite

  - Create test cases for valid user with permissions accessing protected endpoints
  - Create test cases for valid user without permissions receiving 403 Forbidden
  - Create test cases for invalid tokens receiving 401 Unauthorized
  - Create test cases for missing authentication headers
  - _Requirements: 3.1, 3.2, 3.3, 3.4_

- [x] 7. Review implementation against token generation goal

  - Verify that **Authorization (\_jwt_token)** is generated using `AUTH_SECRET_KEY` from `.env`.
  - Verify both **user token generation methods** are implemented correctly:
    - **FE → BE**: uses `get_secret_key` + `generate_token` with payload `{ "id": <user_id>, "exp": <expired_timestamp> }`.
    - **BE → BE**: uses `create_user_token` for service-to-service communication.
  - Ensure test coverage exists for both token types and methods.
  - Confirm that no implementation deviates from the defined rules.
  - _Requirements: Goal verification (Authorization & User Token)_

- [x] 8. Create documentation and usage examples

  - Write comprehensive documentation for the authentication testing framework
  - Create usage examples showing how to test different authentication scenarios
  - Add troubleshooting guide for common authentication testing issues
  - _Requirements: 4.1, 4.2, 4.3_

- [x] 9. Validate and test the authentication framework

  - Write unit tests for all new authentication testing components
  - Create integration tests that verify end-to-end authentication flow
  - Test framework with existing API endpoints to ensure compatibility
  - _Requirements: 1.1, 1.2, 1.3, 5.1, 5.2, 5.3_
