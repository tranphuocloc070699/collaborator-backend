# 📋 **PLAN CHI TIẾT TRIỂN KHAI CẢI THIỆN TEST COVERAGE & WORKFLOW** 
## ⚠️ **UPDATED AFTER CODE REVIEW - CRITICAL ISSUES IDENTIFIED**

## 🎯 **MỤC TIÊU CHÍNH**
1. **🚨 CRITICAL**: Fix empty test methods gây false positive results
2. **🚨 HIGH**: Bổ sung test coverage cho flows thiếu (Deletion, Import) 
3. **🔧 MEDIUM**: Enhance E2E testing với notification verification
4. **🔧 LOW**: Cải thiện permission edge cases testing

---

## 📊 **PHÂN TÍCH HIỆN TRẠNG - UPDATED**

### ✅ **ĐÃ CÓ:**
- Flow 1: Propose & Approve (60% coverage - có bugs) ⚠️
- Flow 2: Rejection & Resubmission (80% coverage) ✅  
- Flow 3: Re-update DONE Profile (90% coverage) ✅
- Permission system refactor hoàn chỉnh ✅
- Mock email system integration ✅

### 🚨 **CRITICAL ISSUES DISCOVERED:**
- **Empty Methods**: `propose_tp()`, `propose_le()` hoàn toàn empty → false positive
- **Missing State Machine Testing**: Không verify state transitions theo Mapping.md
- **Enum Consistency**: Chưa test WorkflowEnum vs RoleEnum mapping

### ❌ **THIẾU HOÀN TOÀN:**
- Flow 4: Deletion Workflow testing (0% coverage)
- Flow 5: Import Workflow testing (0% coverage)
- State machine compliance testing
- Systematic permission boundary testing

---

## 🚨 **PHASE 0: CRITICAL BUG FIXES (IMMEDIATE - 2 DAYS)**
### ⚠️ **MUST FIX BEFORE ANY NEW DEVELOPMENT**

### **Task 0.1: Fix Empty Test Methods - CRITICAL**
**File:** `tests/api/test_wk_collaborator.py`
**Priority:** 🚨 BLOCKER

**Current Broken Code:**
```python
async def propose_tp(self, ...):
    # Không tạo collaborator mới, chỉ kiểm tra quyền propose  
    # Method này được gọi để test workflow, không phải tạo collaborator
    pass  # ← EMPTY METHOD CAUSING FALSE POSITIVE!

async def propose_le(self, ...):
    pass  # ← EMPTY METHOD CAUSING FALSE POSITIVE!
```

**Required Fix:**
```python
async def propose_tp(self, client_with_user, updated_data, cothegui=1, collaborator_id=1):
    """Test propose functionality for ROLE_TRUONG_PHONG"""
    client_with_user.headers["user-id"] = str(users["do"])
    response = await client_with_user.patch(f"/collaborator/{collaborator_id}")
    self.cothegui_asset_response(cothegui, response)
    
    # Verify state transition if successful
    if cothegui == 1:
        detail_response = await client_with_user.get(f"/collaborator/{collaborator_id}")
        assert detail_response.status_code == 200

async def propose_le(self, client_with_user, updated_data, cothegui=1, collaborator_id=1):
    """Test propose functionality for ROLE_TRINH_THI_LE"""  
    client_with_user.headers["user-id"] = str(users["le"])
    response = await client_with_user.patch(f"/collaborator/{collaborator_id}")
    self.cothegui_asset_response(cothegui, response)
    
    # Verify state transition if successful
    if cothegui == 1:
        detail_response = await client_with_user.get(f"/collaborator/{collaborator_id}")
        assert detail_response.status_code == 200
```

**Checklist:**
- [ ] 🚨 Fix `propose_tp()` method với proper PATCH request
- [ ] 🚨 Fix `propose_le()` method với proper PATCH request
- [ ] ✅ Verify all existing tests still pass: `poetry run pytest tests/api/test_wk_collaborator.py -v`
- [ ] ✅ Add proper assertions for HTTP status codes
- [ ] ✅ Add state transition verification
- [ ] 📝 Document the fix in commit message

**Acceptance Criteria:**
- No more empty methods in test suite
- All method calls actually perform HTTP requests
- Proper error handling and assertions
- Tests fail appropriately when they should fail

---

## 🚀 **PHASE 1: BỔ SUNG TEST COVERAGE CHO FLOWS THIẾU**

### **Task 1.1: Implement Deletion Workflow Tests - HIGH PRIORITY**
**File:** `tests/api/test_deletion_workflow.py`
**Priority:** 🚨 HIGH - Missing 40% of core functionality

**Business Context:**
Flow 4 từ `Flow Aggregation.md` - Request Stop Collaboration workflow:
- STATE_BBT_APPROVED → STATE_DELETION_REQUEST_NS (by C2/C3/C4)
- C3 approve → STATE_DELETION_REQUEST_BBT  
- C3 reject → back to STATE_BBT_APPROVED
- C4 approve → STATE_STOPPED
- C4 reject → back to STATE_BBT_APPROVED

**Checklist:**
- [ ] 📁 Tạo test class `TestDeletionWorkflow` 
- [ ] 🔄 Test `STATE_BBT_APPROVED` → `STATE_DELETION_REQUEST_NS` (by C2: users["do"])
- [ ] 🔄 Test `STATE_BBT_APPROVED` → `STATE_DELETION_REQUEST_NS` (by C3: users["le"])  
- [ ] 🔄 Test `STATE_BBT_APPROVED` → `STATE_DELETION_REQUEST_NS` (by C4: users["minhtrung"])
- [ ] ✅ Test ROLE_TRINH_THI_LE approve deletion → `STATE_DELETION_REQUEST_BBT`
- [ ] ❌ Test ROLE_TRINH_THI_LE reject deletion → quay lại `STATE_BBT_APPROVED`
- [ ] ✅ Test ROLE_BBT approve deletion → `STATE_STOPPED`
- [ ] ❌ Test ROLE_BBT reject deletion → quay lại `STATE_BBT_APPROVED`
- [ ] 🛡️ Test permissions: chỉ C2/C3/C4 có thể request stop (ROLE_ANYONE should get 403)
- [ ] 🔄 Test state machine transitions theo Mapping.md lines 11-15
- [ ] 📧 Verify email notifications cho deletion workflow
- [ ] 🚫 Test invalid state transitions (e.g., từ STATE_NEW không thể deletion)

**API Endpoints to Test:**
```python
# Request deletion
PUT /collaborator/{id}/request-stop
# Approve/Reject deletion  
PUT /collaborator/{id}/deletion-approve
PUT /collaborator/{id}/deletion-reject
```

**Code Template:**
```python
@pytest.mark.asyncio
async def test_complete_deletion_workflow(self, client_with_user, db_session):
    """Test Flow 4: Complete Deletion Workflow"""
    # 1. Setup collaborator ở STATE_BBT_APPROVED using existing test helpers
    collaborator_id = await self.setup_approved_collaborator(client_with_user, db_session)
    
    # 2. C2 Request deletion → verify STATE_DELETION_REQUEST_NS
    client_with_user.headers["user-id"] = str(users["do"])  # ROLE_TRUONG_PHONG
    response = await client_with_user.put(f"/collaborator/{collaborator_id}/request-stop")
    assert response.status_code == 202
    
    # 3. C3 approve → verify STATE_DELETION_REQUEST_BBT  
    client_with_user.headers["user-id"] = str(users["le"])  # ROLE_TRINH_THI_LE
    response = await client_with_user.put(f"/collaborator/{collaborator_id}/deletion-approve")
    assert response.status_code == 202
    
    # 4. C4 approve → verify STATE_STOPPED
    client_with_user.headers["user-id"] = str(users["minhtrung"])  # ROLE_BBT
    response = await client_with_user.put(f"/collaborator/{collaborator_id}/deletion-approve")
    assert response.status_code == 202
    
    # 5. Verify final state
    detail_response = await client_with_user.get(f"/collaborator/{collaborator_id}")
    assert detail_response.json()["data"]["state"] == "STATE_STOPPED"
    
    # 6. Verify notifications at each step
    assert get_sent_emails_count() >= 3  # Each approval step sends notification
```

### **Task 1.2: Implement Import Workflow Tests - HIGH PRIORITY**
**File:** `tests/api/test_import_workflow.py`
**Priority:** 🚨 HIGH - Missing 20% of core functionality

**Business Context:**
Flow 5 từ `Flow Aggregation.md` - Import Successful Flow:
- ROLE_TRINH_THI_LE import → direct STATE_BBT_APPROVED (bypasses approval)
- Notify Department Head to assign caretaker
- Only C3 (HR) can import

**Checklist:**
- [ ] 📁 Tạo test class `TestImportWorkflow`
- [ ] 📥 Test ROLE_TRINH_THI_LE import functionality (users["le"])
- [ ] 🔄 Test `IMPORT_DONE` → `STATE_BBT_APPROVED` directly (theo Mapping.md line 17)
- [ ] 📧 Test department head notification after import
- [ ] 👤 Test caretaker assignment workflow trigger
- [ ] 🛡️ Test permissions - chỉ ROLE_TRINH_THI_LE được import (others get 403)
- [ ] ✅ Test import validation và error handling
- [ ] ⚡ Test import bypasses normal approval workflow (no TP approval needed)
- [ ] 🔄 Verify state machine: IMPORT_DONE → STATE_BBT_APPROVED
- [ ] 📊 Test bulk import functionality (if exists)
- [ ] 🚫 Test invalid import data handling

**API Endpoints to Test:**
```python
# Import collaborator
POST /collaborator/import
# Bulk import
POST /collaborator/bulk-import  
# Import status
GET /collaborator/import-status/{import_id}
```

**Code Template:**
```python
@pytest.mark.asyncio
async def test_import_successful_flow(self, client_with_user, db_session):
    """Test Flow 5: Import Successful Flow"""
    clear_email_history()
    
    # 1. Prepare import data
    import_data = {
        "collaborators": [
            {
                "full_name": "Imported Collaborator",
                "email": "imported@example.com", 
                "department_id": 29,
                "fields": [{"id": 1}],
                "contents": [{"id": 1}],
                "care_modes": [{"id": 1}]
            }
        ]
    }
    
    # 2. Import với ROLE_TRINH_THI_LE only
    client_with_user.headers["user-id"] = str(users["le"])  # ROLE_TRINH_THI_LE
    response = await client_with_user.post("/collaborator/import", json=import_data)
    assert response.status_code == 201
    
    # 3. Verify direct STATE_BBT_APPROVED (bypasses normal approval)
    collaborator_id = response.json()["data"]["imported_collaborators"][0]["id"]
    detail_response = await client_with_user.get(f"/collaborator/{collaborator_id}")
    assert detail_response.json()["data"]["state"] == "STATE_BBT_APPROVED"
    
    # 4. Verify department head notification
    assert get_sent_emails_count() >= 1
    
    # 5. Test permission - others cannot import
    client_with_user.headers["user-id"] = str(users["do"])  # ROLE_TRUONG_PHONG
    response = await client_with_user.post("/collaborator/import", json=import_data)
    assert response.status_code == 403  # Forbidden
```

---

## 🔧 **PHASE 2: STATE MACHINE COMPLIANCE TESTING (MEDIUM PRIORITY)**

### **Task 2.1: Implement State Machine Validation Tests**
**File:** `tests/unit/workflow/test_state_machine_compliance.py`
**Priority:** 🔧 MEDIUM - Critical for data integrity

**Business Context:**
Verify all state transitions theo `Mapping.md` are properly enforced:
- Valid transitions work correctly
- Invalid transitions are rejected with proper error codes
- Enum consistency between WorkflowEnum and RoleEnum

**Checklist:**
- [ ] 📁 Tạo test class `TestStateMachineCompliance`
- [ ] 🔄 Test tất cả valid transitions trong Mapping.md (lines 4-17)
- [ ] 🚫 Test invalid transitions bị reject đúng cách
- [ ] 🔍 Verify enum consistency: `WorkflowEnum` vs `RoleEnum`
- [ ] 👥 Test role permissions theo từng state
- [ ] 🔄 Test clone mechanism cho re-update workflow (line 10)
- [ ] ✅ Validate state machine integrity
- [ ] 🔀 Test concurrent state transitions
- [ ] 📊 Test state history tracking (if exists)

**Code Template:**
```python
@pytest.mark.parametrize("current_state,actor_role,action,expected_next_state,should_succeed", [
    # Valid transitions from Mapping.md
    ("STATE_NEW", "ROLE_TRUONG_PHONG", "approve", "STATE_TRUONG_PHONG_APPROVED", True),
    ("STATE_NEW", "ROLE_TRUONG_PHONG", "reject", "STATE_REJECTED", True),
    ("STATE_TRUONG_PHONG_APPROVED", "ROLE_TRINH_THI_LE", "approve", "STATE_LE_APPROVED", True),
    ("STATE_LE_APPROVED", "ROLE_BBT", "approve", "STATE_BBT_APPROVED", True),
    
    # Invalid transitions - should fail
    ("STATE_NEW", "ROLE_BBT", "approve", None, False),  # BBT cannot approve from NEW
    ("STATE_TRUONG_PHONG_APPROVED", "ROLE_TRUONG_PHONG", "approve", None, False),  # TP cannot approve twice
    ("STATE_STOPPED", "ROLE_ANYONE", "approve", None, False),  # Cannot approve stopped collaborator
])
async def test_state_machine_transitions(self, current_state, actor_role, action, expected_next_state, should_succeed):
    """Test all state transitions from Mapping.md"""
    # Setup collaborator in current_state
    collaborator_id = await self.setup_collaborator_in_state(current_state)
    
    # Attempt transition with specified actor
    user_id = self.get_user_for_role(actor_role)
    response = await self.perform_action(collaborator_id, action, user_id)
    
    if should_succeed:
        assert response.status_code in [200, 202]
        if expected_next_state:
            # Verify state transition
            detail = await self.get_collaborator_detail(collaborator_id)
            assert detail["state"] == expected_next_state
    else:
        assert response.status_code == 403  # Forbidden
```

---

## 📧 **PHASE 3: ENHANCE E2E NOTIFICATION TESTING (LOW PRIORITY)**

### **Task 3.1: Complete Workflow với Notifications - ENHANCEMENT**
**File:** `tests/api/test_e2e_notifications.py`
**Priority:** 🔧 LOW - Enhancement, existing basic coverage OK

**Business Context:**
Current code đã có basic email testing với `clear_email_history()`, `get_sent_emails_count()`.
Cần enhance để comprehensive testing notification system.

**Checklist:**
- [ ] 📁 Tạo test class `TestE2ENotifications`
- [ ] 🔄 Test complete workflow từ create → approve → notifications
- [ ] 📧 Verify email recipients cho từng step (TP, LE, BBT)
- [ ] 📝 Verify email content và templates
- [ ] 🚫 Test notification failure scenarios
- [ ] 🔀 Test concurrent notification handling
- [ ] 🔌 Mock email service integration testing
- [ ] 📊 Test notification retry mechanism (if exists)
- [ ] 🕒 Test notification timing và scheduling

**Code Template:**
```python
@pytest.mark.asyncio
async def test_complete_workflow_notifications(self, client_with_user, db_session):
    """Test complete workflow với full notification verification"""
    clear_email_history()
    
    # 1. Create collaborator → verify creation notification
    collaborator_id = await self.create_test_collaborator(client_with_user, db_session)
    assert get_sent_emails_count() >= 1  # Creation notification
    
    # 2. TP approve → verify TP notification
    await self.approve_with_user(collaborator_id, users["do"])  # ROLE_TRUONG_PHONG
    assert get_sent_emails_count() >= 2  # TP approval notification
    
    # 3. LE approve → verify LE notification  
    await self.approve_with_user(collaborator_id, users["le"])  # ROLE_TRINH_THI_LE
    assert get_sent_emails_count() >= 3  # LE approval notification
    
    # 4. BBT approve → verify final notification
    await self.approve_with_user(collaborator_id, users["minhtrung"])  # ROLE_BBT
    assert get_sent_emails_count() >= 4  # Final approval notification
    
    # 5. Verify email recipients và content
    mock_notifier = get_mock_notifier_from_service(CollaboratorService)
    if mock_notifier:
        notifications = mock_notifier.sent_notifications
        assert len(notifications) >= 4
        # Verify each notification has correct recipients
        for notification in notifications:
            assert "to" in notification
            assert "subject" in notification
            assert "body" in notification
```

---

## ✅ **UPDATED MASTER CHECKLIST - REVISED IMPLEMENTATION ORDER**

### 🚨 **PHASE 0: CRITICAL FIXES (2 days) - MUST DO FIRST**
- [ ] **Day 1:** Fix `propose_tp()` và `propose_le()` empty methods
- [ ] **Day 1:** Verify all existing tests still pass after fixes
- [ ] **Day 2:** Add proper state transition verification to fixed methods

### 🚀 **PHASE 1: MISSING WORKFLOWS (1 week)**
- [ ] **Day 1-2:** Implement Deletion Workflow Tests (Task 1.1) - HIGH PRIORITY
- [ ] **Day 3-4:** Implement Import Workflow Tests (Task 1.2) - HIGH PRIORITY
- [ ] **Day 5:** Integration testing cho new workflows

### 🔧 **PHASE 2: STATE MACHINE & VALIDATION (3 days)**
- [ ] **Day 1-2:** State Machine Compliance Testing (Task 2.1) - MEDIUM PRIORITY
- [ ] **Day 3:** Enum consistency validation và edge case testing

### 📧 **PHASE 3: ENHANCEMENTS (Optional - 2 days)**
- [ ] **Day 1:** Enhanced E2E Notification Testing (Task 3.1) - LOW PRIORITY
- [ ] **Day 2:** Documentation updates và code cleanup

### **Final Verification:**
- [ ] 🚨 All critical bugs fixed: `poetry run pytest tests/api/test_wk_collaborator.py::TestWorkflowCollaborator -v`
- [ ] ✅ All new workflows tested: `poetry run pytest tests/api/test_deletion_workflow.py tests/api/test_import_workflow.py -v`
- [ ] 📊 Test coverage report: `poetry run pytest --cov=app.modules.collaborator --cov-report=html`
- [ ] 🔄 State machine compliance: `poetry run pytest tests/unit/workflow/ -v`
- [ ] 📝 Documentation updated
- [ ] 🚀 Ready for production deployment

---

## 🎯 **UPDATED SUCCESS CRITERIA**

| **Metric** | **Current Status** | **Target** | **Priority** |
|------------|-------------------|------------|--------------|
| **Critical Bug Count** | 2 (empty methods) | 0 | 🚨 CRITICAL |
| **Workflow Coverage** | 60% (3/5 flows) | 100% (5/5 flows) | 🚨 HIGH |
| **Method Implementation** | 80% (empty methods) | 100% | 🚨 HIGH |
| **State Machine Testing** | 0% | 100% | 🔧 MEDIUM |
| **E2E Notification Testing** | Basic | Comprehensive | 🔧 LOW |

**Revised Timeline:** 2 weeks (thay vì 3 weeks)
**Resources Required:** 1 senior developer
**Risk Level:** MEDIUM → LOW (sau khi fix critical bugs)

## 🚨 **IMMEDIATE ACTION PLAN:**

1. **STOP** - Không implement test plan cũ
2. **FIX** - Sửa empty methods trong Phase 0 trước tiên 
3. **IMPLEMENT** - Theo revised implementation order
4. **VERIFY** - Run tests sau mỗi phase

**Test plan này đã được cập nhật dựa trên code review chi tiết và sẵn sàng để implement!**
