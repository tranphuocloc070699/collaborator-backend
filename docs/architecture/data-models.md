# Data Models

This document details the core domain models (entities) of the application. These models are defined using SQLAlchemy ORM in the `domain/models.py` file of each respective module.

## Core Entities

### Collaborator (`app/modules/collaborator/domain/models.py`)

This is the central entity of the application. It represents an external collaborator.

-   **Key Attributes**: `id`, `full_name`, `email`, `phone`, `department_id`, `state`, `proposer_id`.
-   **Relationships**:
    -   Many-to-One with `Department`.
    -   Many-to-One with `Profile` (as proposer).
    -   Many-to-Many with `CollaborativeField`, `CollaborativeContent`, and `CareMode`.
    -   Many-to-Many with `Profile` (as followers).

### Department (`app/modules/department/domain/models.py`)

Represents an internal department that a collaborator can be associated with.

-   **Key Attributes**: `id`, `name`, `pro_id` (profile ID of the department head).
-   **Relationships**:
    -   One-to-Many with `Collaborator`.
    -   One-to-One with `Profile` (as department head).

### Profile (`app/modules/profile/domain/models.py`)

Represents an internal user profile, which can act as a proposer, department head, or follower.

-   **Key Attributes**: `id`, `user_id`, `full_name`, `pro_dep_pos` (a JSON field storing department and position info).
-   **Relationships**:
    -   One-to-Many with `Collaborator` (as proposer).
    -   Many-to-Many with `Collaborator` (as follower).

### Transfer (`app/modules/transfer/domain/models.py`)

Logs the state transitions and approval steps for a collaborator's workflow.

-   **Key Attributes**: `id`, `collaborator_id`, `step_id`, `next_step_id`, `before_state`, `after_state`.
-   **Relationships**:
    -   Many-to-One with `Collaborator`.

### Supporting Entities

-   **CollaborativeField**: Represents a field of expertise.
-   **CollaborativeContent**: Represents a type of content contribution.
-   **CareMode**: Represents a mode of care or interaction with a collaborator.