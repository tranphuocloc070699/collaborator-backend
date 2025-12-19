# **Collaborator Service Workflow - Detailed Flow Explanation**

## **Flow 1: Propose & Approve New Profile**

**Description:**
This is the main workflow when a new collaborator profile is created.

**Actors:**

* C1: ROLE\_ANYONE (Employee)
* C2: ROLE\_TRUONG\_PHONG (Department Head)
* C3: ROLE\_TRINH\_THI\_LE (HR)
* C4: ROLE\_BBT (Editorial Board)

**Flow:**

1. C1 creates a new collaborator → `STATE_NEW`.
2. C2 approves → `STATE_TRUONG_PHONG_APPROVED`.
3. C2 rejects → `STATE_REJECTED`.
4. C3 approves → `STATE_LE_APPROVED`.
5. C3 rejects → `STATE_REJECTED`.
6. C4 approves → `STATE_BBT_APPROVED` (DONE).
7. C4 rejects → `STATE_REJECTED`.

**Purpose:** Ensures proper multi-level approval according to role hierarchy.

---

## **Flow 2: Reject Profile**

**Description:**
Handles the scenario where any approver rejects a profile.

**Actors:** Any role allowed to approve/reject at current state.

**Flow:**

1. Current approver rejects the profile → `STATE_REJECTED`.
2. Original proposer edits the profile → resubmits → `STATE_NEW`.

**Purpose:** Allows correction and resubmission after rejection.

---

## **Flow 3: Re-update DONE Profile**

**Description:**
Used when a completed profile (`STATE_BBT_APPROVED`) needs to be updated.

**Actors:** Any role with permission to re-update.

**Flow:**

1. Trigger re-update on DONE profile → clone profile → `STATE_NEW (Clone Record)`.
2. Approval workflow starts again from the cloned record:

   * Department Head (C2) approves → `STATE_TRUONG_PHONG_APPROVED`.
   * HR (C3) approves → `STATE_LE_APPROVED`.
   * Editorial Board (C4) approves → `STATE_BBT_APPROVED` (DONE).
3. Once approved, cloned data syncs back to the original profile.
4. Cloned record is deleted.

**Purpose:** Maintains original profile integrity while allowing updates.

---

## **Flow 4: Request Stop Collaboration (Deletion Flow)**

**Description:**
Used to stop collaboration with an approved collaborator.

**Actors:**

* C2: Department Head
* C3: HR
* C4: Editorial Board

**Flow:**

1. Request stop on DONE profile → `STATE_DELETION_REQUEST_NS`.
2. C3 approves → `STATE_DELETION_REQUEST_BBT`.
3. C3 rejects → revert → `STATE_BBT_APPROVED` (DONE).
4. C4 approves → `STATE_STOPPED`.
5. C4 rejects → revert → `STATE_BBT_APPROVED` (DONE).

**Purpose:** Provides controlled termination of collaboration.

---

## **Flow 5: Import Successful Flow**

**Description:**
Handles importing collaborator profiles from external sources (Excel, etc.).

**Actors:**

* C3: ROLE\_TRINH\_THI\_LE (HR) — only this role can import.

**Flow:**

1. HR imports the profile → `STATE_BBT_APPROVED` (DONE).
2. Notify relevant Department Head(s) to assign caretaker → `ASSIGN_CARETAKER`.

**Purpose:** Automates the initial approval for imported profiles and triggers caretaker assignment.

---

## **Legend / Status Color Mapping**

| Status Enum                   | Color       | Meaning                     |
| ----------------------------- | ----------- | --------------------------- |
| `STATE_NEW`                   | Yellow      | Newly proposed              |
| `STATE_TRUONG_PHONG_APPROVED` | Light Blue  | Approved by Department Head |
| `STATE_LE_APPROVED`           | Light Green | Approved by HR              |
| `STATE_BBT_APPROVED`          | Green       | Fully approved (DONE)       |
| `STATE_REJECTED`              | Red         | Rejected                    |
| `STATE_DELETION_REQUEST_*`    | Yellow      | Pending deletion approval   |
| `STATE_STOPPED`               | Red         | Collaboration stopped       |

---


flowchart TD
    %% Luồng 1: Tạo & Duyệt Hồ sơ Mới
    A1["ROLE_ANYONE C1 - Nhân viên"] -->|Propose| B1["STATE_NEW"]
    B1 -->|approve by ROLE_TRUONG_PHONG C2| C1["STATE_TRUONG_PHONG_APPROVED"]
    B1 -->|reject by ROLE_TRUONG_PHONG C2| R1["STATE_REJECTED"]
    C1 -->|approve by ROLE_TRINH_THI_LE C3| D1["STATE_LE_APPROVED"]
    C1 -->|reject by ROLE_TRINH_THI_LE C3| R1
    D1 -->|approve by ROLE_BBT C4| E1["STATE_BBT_APPROVED"]
    D1 -->|reject by ROLE_BBT C4| R1

    %% Luồng 2: Từ chối hồ sơ
    R1 -->|update/resubmit by any role| B1

    %% Luồng 3: Re-update hồ sơ DONE
    E1 -->|re_update by any role| B1

    %% Luồng 4: Đề xuất & duyệt ngừng hợp tác
    E1 -->|request_stop by ROLE_TRUONG_PHONG / ROLE_TRINH_THI_LE / ROLE_BBT| S1["STATE_DELETION_REQUEST_NS"]
    S1 -->|approve by ROLE_TRINH_THI_LE C3| S2["STATE_DELETION_REQUEST_BBT"]
    S1 -->|reject by ROLE_TRINH_THI_LE C3| E1
    S2 -->|approve by ROLE_BBT C4| STOP["STATE_STOPPED"]
    S2 -->|reject by ROLE_BBT C4| E1

    %% Luồng 5: Import hồ sơ thành công
    L1["ROLE_TRINH_THI_LE C3 - Import Success"] -->|import_successful| E1
    L1 -->|notify TP/Department| C1
