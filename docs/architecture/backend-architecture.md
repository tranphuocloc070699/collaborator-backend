# Backend Architecture Overview

This document describes the high-level patterns and structure of the backend service.

## Overview

The backend is a modular monolith built with Python and FastAPI. It follows principles of **Clean Architecture**, separating concerns into distinct layers within each feature module: `api`, `application`, `domain`, and `infrastructure`. This approach promotes maintainability, testability, and clear boundaries between business logic and technical implementation details.

## Core Patterns

### Unit of Work (UoW)

The application extensively uses the **Unit of Work pattern** to manage database transactions. The `UnitOfWork` class in `app/infrastructure/unit_of_work.py` provides a session-managed context that ensures a group of operations either complete successfully or are rolled back together. This guarantees data consistency. Repositories are accessed through the UoW instance to ensure they share the same database session.

### Repository Pattern

Data access is abstracted through the **Repository Pattern**. Each domain model has a corresponding repository (e.g., `CollaboratorRepository`) that encapsulates the logic for querying and persisting data. This decouples the application services from the specific data storage technology (SQLAlchemy).

### Dependency Injection

FastAPI's dependency injection system is used throughout the application to provide services, repositories, and the Unit of Work to the API layer. This is evident in the `app/dependencies.py` file and the use of `Depends()` in the API routers.

## Request Lifecycle

A typical request flows through the system as follows:

1.  **API Layer (`router.py`)**: The request is received by a FastAPI endpoint. Dependencies (like the `CollaboratorService` and `UnitOfWork`) are injected.
2.  **Application Layer (`service.py`)**: The service class contains the core application logic. It orchestrates the workflow, validates data using Pydantic schemas, and uses domain models and repositories to perform business operations.
3.  **Domain Layer (`models.py`)**: The service interacts with domain models (SQLAlchemy entities) which represent the core business concepts.
4.  **Infrastructure Layer (`repository.py`)**: The service calls methods on the repository to interact with the database. The repository translates these calls into SQLAlchemy queries.
5.  **Unit of Work**: The UoW manages the transaction, committing the changes upon successful completion of the service method or rolling back in case of an error.