# Technology Stack

This document provides the definitive list of technologies, frameworks, and libraries for this project. All development must adhere to these choices and versions.

## Backend

| Category | Technology | Version(s) | Purpose |
| :--- | :--- | :--- | :--- |
| **Language** | Python | ~3.10+ | Core application language |
| **Framework** | FastAPI | latest | High-performance web framework |
| **ORM** | SQLAlchemy | latest | Database object-relational mapper |
| **Async Driver** | asyncmy | latest | Async driver for MySQL |
| **Database** | MySQL, SQLite | latest | Primary and testing databases |
| **Migrations** | Alembic | latest | Database schema migrations |
| **Data Validation**| Pydantic | latest | Data validation and settings management |
| **Dependency Mgt**| Poetry | latest | Dependency management and packaging |

## Testing

| Category | Technology | Version(s) | Purpose |
| :--- | :--- | :--- | :--- |
| **Framework** | Pytest | latest | Core testing framework |
| **Async Support** | pytest-asyncio | latest | Support for async tests |
| **HTTP Client** | HTTPX | latest | Async HTTP client for API testing |

## Core Infrastructure & Services

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **CI/CD** | GitHub Actions | Automated testing and deployment pipelines |
| **Logging** | Python `logging` | Structured and file-based application logging |
| **Caching** | Redis / Memcached | In-memory caching for performance (optional) |
| **Messaging** | RabbitMQ (aio-pika) | Asynchronous event handling via Outbox pattern |