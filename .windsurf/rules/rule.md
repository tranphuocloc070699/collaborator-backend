---
trigger: always_on
---

# Repository Guidelines

## 👨‍🏫 Documentation Reading Instructions

Based on your role, **before starting any task, you are required to read and fully understand all documents listed in the *Architecture Documentation Index*** below.

This index is the **single source of truth** for the entire project. Every design, implementation, debugging, or optimization decision **must strictly follow** these documents.

---

## Project Structure

* 📂 The `cores` directory is a **shared submodule** across all microservices.
* ❌ **Do not modify** any code inside `cores`.
* ❌ **No tests are required** for the code inside `cores`.

### Rules

1. `cores` is a shared microservice submodule → you are **not allowed** to edit or test inside this folder.
2. Do **not** use shim imports.
3. Do **not** import from `cores_old`. Only import from `cores`.
4. This project uses **Poetry**. Always run tests using:

   ```bash
   poetry run pytest
   ```
5. All tests must run against MySQL. Do not use SQLite for testing, since system features (e.g., JSON fields, constraints, indexes) are tightly coupled with MySQL.
---

# Architecture Documentation Index

This index provides a comprehensive overview of all architecture-related documents for the project. It is recommended to read them in the order presented to gain a full understanding of the system.

## 1. Core Architecture

### [Technology Stack](docs/architecture/tech-stack.md)

The definitive list of all technologies, frameworks, libraries, and tools used in this project, including specific version constraints. This is the single source of truth for the project's tech stack.

### [Unified Project Structure](docs/architecture/unified-project-structure.md)

A detailed explanation of the project's directory and code organization, outlining the purpose of each module and the overall architectural pattern.

### [Coding Standards](docs/architecture/coding-standards.md)

Defines the coding conventions, style guidelines, and best practices that all developers (human and AI) must follow to ensure code consistency and maintainability.

### [Testing Strategy](docs/architecture/testing-strategy.md)

Outlines the project's approach to testing, including unit, integration, and end-to-end testing strategies, as well as tooling and coverage requirements.

---

## 2. Backend Architecture

### [Backend Architecture Overview](docs/architecture/backend-architecture.md)

Describes the high-level backend architecture, including the modular service pattern, the use of the Unit of Work pattern, and the overall request lifecycle.

### [Data Models](docs/architecture/data-models.md)

Details the core domain entities of the application, their attributes, and their relationships.

### [Database Schema](docs/architecture/database-schema.md)

Provides an overview of the database schema, including tables, columns, and relationships, as derived from the SQLAlchemy models and Alembic migrations.

### [Internal Service Integrations](docs/architecture/external-apis.md)

Documents the internal RPC clients used to communicate with other microservices within the broader ecosystem, such as Auth, User, and Profile services.
