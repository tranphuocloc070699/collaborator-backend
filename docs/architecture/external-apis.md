# Internal Service Integrations (RPC Clients)

This application functions as a microservice and communicates with other internal services via RPC (Remote Procedure Call) style clients. These clients abstract the details of the HTTP requests.

## Core RPC Clients

The primary RPC clients are located in `cores/repository/rpc/`.

### `ProfileClient` (`cores/repository/rpc/profile_client.py`)

-   **Purpose**: To fetch data from the Profile service.
-   **Key Methods**:
    -   `get_paging_list_user_dep_pos`: Fetches user, department, and position information.
    -   `find_by_user_id`: Retrieves a profile based on a user ID.
-   **Authentication**: Uses service-to-service authentication with JWTs.

### `UserClient` (`cores/repository/rpc/user_client.py`)

-   **Purpose**: To interact with the User service for authentication and user information.
-   **Key Methods**:
    -   `get_me`: Fetches the profile of the currently authenticated user.
    -   `check_permission`: Verifies if a user has permission to access a specific route.
    -   `validate_token`: Validates a user's token.

### `NotifierClient` (`cores/repository/rpc/notifier_client.py`)

-   **Purpose**: To send notifications (e.g., emails) via the Notifier service.
-   **Key Methods**:
    -   `push_notify`: Sends a notification to a list of user IDs. This is used for the approval workflow emails.