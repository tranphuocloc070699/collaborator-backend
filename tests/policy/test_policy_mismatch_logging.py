import logging

import pytest
from fastapi import status

from app.utils.test_util import get_user_mapping, prepare_profile_for_test


@pytest.mark.asyncio
async def test_field_insert_mismatch_logs_warning(client_with_user, db_session, caplog, monkeypatch):
    users = get_user_mapping()
    await prepare_profile_for_test(db_session)

    # Create a field to use in association
    client_with_user.headers["user-id"] = str(users["le"])  # ensure can create field
    field_resp = await client_with_user.post("/collaborative-field/", json={"field": "policy-mismatch"})
    assert field_resp.status_code == status.HTTP_201_CREATED
    field_id = field_resp.json()["data"]["id"]

    # Create a collaborator
    collab_payload = {
        "full_name": "Mismatch Test",
        "email": "mismatch@example.com",
        "phone": "0900000000",
        "department_id": 10,
        "type_id": 1,
        "fields": [],
        "contents": [],
        "care_modes": [],
    }
    create_resp = await client_with_user.post("/collaborator/", json=collab_payload)
    assert create_resp.status_code == status.HTTP_201_CREATED
    collaborator_id = create_resp.json()["data"]["id"]

    # Simulate: legacy allows update but policy denies
    async def _allow_legacy(*args, **kwargs):
        return True

    def _deny_policy(*args, **kwargs):
        return False

    from app.depends.factory import Employee
    from app.modules.authorization.application.policies import CollaboratorPolicy

    monkeypatch.setattr(Employee, "check_can_update", _allow_legacy, raising=False)
    monkeypatch.setattr(CollaboratorPolicy, "can_update_draft", _deny_policy, raising=False)

    # Use a user with limited rights to keep policy denial realistic
    client_with_user.headers["user-id"] = str(users["do"])  # TruongPhong in tests

    with caplog.at_level(logging.WARNING, logger="general"):
        resp = await client_with_user.post(
            f"/collaborator/{collaborator_id}/fields",
            json={"fields": [{"id": field_id}]},
        )

    assert resp.status_code == status.HTTP_202_ACCEPTED
    # Verify warning logged
    assert any(
        "CollaboratorPolicy denies field update while legacy allows" in rec.getMessage()
        for rec in caplog.records
    )


@pytest.mark.asyncio
async def test_update_department_change_mismatch_logs_warning(client_with_user, db_session, caplog, monkeypatch):
    users = get_user_mapping()
    await prepare_profile_for_test(db_session)

    # Create a collaborator as user Le
    client_with_user.headers["user-id"] = str(users["le"])  # TRINH_THI_LE
    collab_payload = {
        "full_name": "Dept Change Test",
        "email": "dept@example.com",
        "phone": "0900000001",
        "department_id": 10,
        "type_id": 1,
        "fields": [],
        "contents": [],
        "care_modes": [],
    }
    create_resp = await client_with_user.post("/collaborator/", json=collab_payload)
    assert create_resp.status_code == status.HTTP_201_CREATED
    collaborator_id = create_resp.json()["data"]["id"]

    # Simulate mismatch: legacy allows, policy denies
    async def _allow_legacy(*args, **kwargs):
        return True

    def _deny_policy(*args, **kwargs):
        return False

    from app.depends.factory import Employee
    from app.modules.authorization.application.policies import CollaboratorPolicy

    monkeypatch.setattr(Employee, "check_can_update", _allow_legacy, raising=False)
    monkeypatch.setattr(CollaboratorPolicy, "can_update_draft", _deny_policy, raising=False)

    # Attempt to change department as Le (who normally has broad rights). Policy is forced to deny.
    with caplog.at_level(logging.WARNING, logger="general"):
        resp = await client_with_user.put(
            f"/collaborator/{collaborator_id}", json={"department_id": 30}
        )

    # Expect 403 due to enforced policy, but mismatch warning should be logged
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    assert any(
        "CollaboratorPolicy denies update (department change) while legacy Employee allows" in rec.getMessage()
        or "CollaboratorPolicy denies update while legacy Employee allows" in rec.getMessage()
        for rec in caplog.records
    )