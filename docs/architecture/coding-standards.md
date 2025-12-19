# Coding Standards

This document outlines the coding standards and conventions for the project. Consistency is key to maintainability, especially when working with AI agents.

## General Principles

1.  **Language**: All backend code is written in Python 3.10+.
2.  **Formatting**: Code should be formatted using an automated tool like Black or Ruff to ensure consistency.
3.  **Style Guide**: Follow PEP 8 guidelines for all Python code.
4.  **Type Hinting**: All functions and methods must have type hints for arguments and return values. This is critical for both static analysis and AI agent comprehension.
5.  **Modularity**: Follow the established modular architecture. Business logic should be encapsulated within the appropriate feature module.

## Naming Conventions

-   **Modules/Files**: `snake_case.py` (e.g., `collaborator_service.py`).
-   **Classes**: `PascalCase` (e.g., `CollaboratorRepository`).
-   **Functions/Methods/Variables**: `snake_case` (e.g., `get_collaborator_by_id`).
-   **Constants**: `UPPER_SNAKE_CASE` (e.g., `DEFAULT_PAGE_SIZE`).

## Pydantic Schemas

-   Use Pydantic for all data validation and serialization (DTOs).
-   Schemas should be defined in the `application/schemas.py` file of each module.
-   Use descriptive names for schemas, such as `CollaboratorCreate`, `CollaboratorUpdate`, `CollaboratorOut`.

## SQLAlchemy Models

-   Define all ORM models in the `domain/models.py` file of each module.
-   Models should inherit from the `Base` class in `cores/component/sqlalchemy.py`.
-   Use relationships to define associations between models, but be mindful of lazy loading performance implications.

## Logging

-   Use the centralized `ApiLogger` from `cores/logger/logging.py` for all application logging.
-   Do not use `print()` statements for debugging or logging in production code.
-   Provide structured context in logs where possible (e.g., `ApiLogger.info("User created", extra={"user_id": 123})`).
```

---

### **`docs/architecture/testing-strategy.md` - Testing Strategy**

```markdown
# Testing Strategy

This document outlines the approach to automated testing for the project, ensuring code quality, reliability, and maintainability.

## Frameworks and Tools

-   **Testing Framework**: `pytest` is the standard framework for all tests.
-   **HTTP Client**: `httpx.AsyncClient` is used for testing API endpoints asynchronously.
-   **Database**: Tests run against a dedicated test database (SQLite or a separate MySQL DB) to ensure isolation.

## Test Organization

-   The `tests/` directory mirrors the structure of the `app/` directory.
-   API tests are located in `tests/api/`.
-   Test files should be named `test_*.py` (e.g., `test_collaborator.py`).
-   Tests within files should be organized into classes (e.g., `TestCollaborator`).

## Types of Tests

1.  **Unit Tests**: While the current structure leans heavily on integration tests, unit tests should be written for complex business logic, utility functions, and services that can be tested in isolation.
2.  **Integration Tests**: The primary focus of the current test suite is integration testing. These tests cover the full request-response cycle of the API, including database interactions. They are crucial for verifying that different parts of the system work together correctly.
3.  **Workflow Tests**: The project includes tests that cover entire user workflows (e.g., `test_flow1_propose_approve.py`). These are a form of end-to-end test at the API level, ensuring that a sequence of API calls produces the correct state in the system.

## Test Practices

-   **Fixtures**: `pytest` fixtures are used extensively to set up test data and clients (e.g., `client_with_user`, `db_session`).
-   **Data Isolation**: Each test function runs in its own database transaction which is rolled back at the end of the test, ensuring that tests do not interfere with each other.
-   **Assertions**: Assertions should be clear and specific, checking status codes, response body content, and database state changes.
```

---
