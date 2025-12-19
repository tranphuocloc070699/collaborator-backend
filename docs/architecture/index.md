# Architecture Documentation Index

This index provides a comprehensive overview of all architecture-related documents for the project. It is recommended to read them in the order presented to gain a full understanding of the system.

## 1. Core Architecture

### [Technology Stack](./tech-stack.md)

The definitive list of all technologies, frameworks, libraries, and tools used in this project, including specific version constraints. This is the single source of truth for the project's tech stack.

### [Unified Project Structure](./unified-project-structure.md)

A detailed explanation of the project's directory and code organization, outlining the purpose of each module and the overall architectural pattern.

### [Coding Standards](./coding-standards.md)

Defines the coding conventions, style guidelines, and best practices that all developers (human and AI) must follow to ensure code consistency and maintainability.

### [Testing Strategy](./testing-strategy.md)

Outlines the project's approach to testing, including unit, integration, and end-to-end testing strategies, as well as tooling and coverage requirements.

## 2. Backend Architecture

### [Backend Architecture Overview](./backend-architecture.md)

Describes the high-level backend architecture, including the modular service pattern, the use of the Unit of Work pattern, and the overall request lifecycle.

### [Data Models](./data-models.md)

Details the core domain entities of the application, their attributes, and their relationships.

### [Database Schema](./database-schema.md)

Provides an overview of the database schema, including tables, columns, and relationships, as derived from the SQLAlchemy models and Alembic migrations.

### [REST API Specification](./rest-api-spec.md)

A high-level summary of the main API endpoints, their purpose, request/response formats, and authentication requirements.

### [Internal Service Integrations](./external-apis.md)

Documents the internal RPC clients used to communicate with other microservices within the broader ecosystem, such as Auth, User, and Profile services.