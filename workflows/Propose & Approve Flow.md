Collaborator Service Workflow - Detailed Flow Explanation
Flow 1: Propose & Approve New Profile

Description:
This is the main workflow when a new collaborator profile is created.

Actors:

C1: ROLE_ANYONE (Employee)

C2: ROLE_TRUONG_PHONG (Department Head)

C3: ROLE_TRINH_THI_LE (HR)

C4: ROLE_BBT (Editorial Board)

Flow:

C1 creates a new collaborator → STATE_NEW.

C2 approves → STATE_TRUONG_PHONG_APPROVED.

C2 rejects → STATE_REJECTED.

C3 approves → STATE_LE_APPROVED.

C3 rejects → STATE_REJECTED.

C4 approves → STATE_BBT_APPROVED (DONE).

C4 rejects → STATE_REJECTED.

Purpose: Ensures proper multi-level approval according to role hierarchy.

flowchart TD
    A["ROLE_ANYONE C1 - Nhân viên"] -->|Propose| B["STATE_NEW"]
    B -->|Approve by ROLE_TRUONG_PHONG C2| C["STATE_TRUONG_PHONG_APPROVED"]
    B -->|Reject by ROLE_TRUONG_PHONG C2| R["STATE_REJECTED"]
    C -->|Approve by ROLE_TRINH_THI_LE C3| D["STATE_LE_APPROVED"]
    C -->|Reject by ROLE_TRINH_THI_LE C3| R
    D -->|Approve by ROLE_BBT C4| E["STATE_BBT_APPROVED"]
    D -->|Reject by ROLE_BBT C4| R
