# Unified Project Structure

This document explains the directory structure and code organization of the project. Adhering to this structure is crucial for maintaining consistency and scalability.

## High-Level Overview

The project follows a modular, service-oriented architecture inspired by **Clean Architecture** and **Domain-Driven Design (DDD)** principles. The codebase is divided into two main directories: `app` for the application code and `cores` for shared, cross-cutting concerns.

## Top-Level Directories

-   **`.bmad-core/`**: Contains the core framework for the Breakthrough Method of Agile AI-driven Development (BMAD-METHOD). This includes definitions for AI agent personas, workflows, tasks, and templates that guide the development process.
-   **`app/`**: The main application source code.
-   **`cores/`**: Shared core components, utilities, and configurations that can be used across different services or modules.
-   **`migrations/`**: Contains Alembic database migration scripts.
-   **`tests/`**: Contains all automated tests, mirroring the structure of the `app` directory.

## `app` Directory Structure

The `app` directory is organized by feature modules (e.g., `collaborator`, `department`). Each module follows a vertical slice architecture, containing all the necessary layers for that feature.

```app/
└── modules/
    └── [feature_name]/
        ├── api/
        │   └── v1/
        │       └── router.py       # FastAPI routers and endpoints
        ├── application/
        │   ├── schemas.py          # Pydantic schemas (DTOs)
        │   └── service.py          # Application logic, use cases
        ├── domain/
        │   ├── models.py           # SQLAlchemy ORM models (Entities)
        │   ├── interfaces.py       # Abstract repository interfaces
        │   └── exceptions.py       # Custom domain exceptions
        └── infrastructure/
            └── repository.py       # Concrete repository implementations
```

-   **`api/`**: Exposes the feature to the outside world via RESTful API endpoints.
-   **`application/`**: Contains the core business logic (use cases). It orchestrates the domain models and repositories to perform tasks. `schemas.py` defines the data transfer objects (DTOs).
-   **`domain/`**: Represents the core of the business logic. `models.py` contains the data structures and their rules (Entities).
-   **`infrastructure/`**: Implements interfaces defined in the domain layer, such as database repositories. This layer handles communication with external systems like databases.

## `cores` Directory Structure

The `cores` directory contains shared components that are not specific to any single business module.

-   **`component/`**: Reusable components like database connections, caching clients, etc.
-   **`config/`**: Centralized application configuration.
-   **`depends/`**: FastAPI dependency injection functions.
-   **`errors/`**: Custom error and exception classes.
-   **`events/`**: Components for handling asynchronous events (Event Bus, Publisher).
-   **`middleware/`**: Custom FastAPI middleware.
-   **`repository/`**: Base repository classes and RPC clients for communicating with other microservices.
```