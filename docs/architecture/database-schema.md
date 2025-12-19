# Database Schema

This document provides an overview of the database schema and how it is managed.

## Schema Management

The database schema is defined and managed using **SQLAlchemy ORM** and **Alembic**.

-   **ORM Models**: The schema is defined declaratively through Python classes in the `domain/models.py` file of each module. These classes inherit from a `Base` declarative base.
-   **Alembic Migrations**: All changes to the schema (creating tables, adding columns, etc.) are managed through Alembic migration scripts located in the `migrations/versions/` directory. This ensures that database changes are version-controlled and can be applied consistently across different environments.

## Key Tables

The database schema directly corresponds to the SQLAlchemy models defined in the `data-models.md` document. The main tables include:

-   `collaborator`: Stores information about collaborators.
-   `department`: Stores department information.
-   `profile`: Stores internal user profile data.
-   `transfer`: Tracks the approval workflow history.
-   `collaborator_type`, `collaborative_field`, `collaborative_content`, `care_mode`: Lookup tables for collaborator attributes.
-   `collaborator_field`, `collaborator_content`, `collaborator_care_mode`, `collaborator_follower`: Association tables for many-to-many relationships.

To get the most up-to-date schema details, developers should refer to the SQLAlchemy models and the latest Alembic migration scripts.