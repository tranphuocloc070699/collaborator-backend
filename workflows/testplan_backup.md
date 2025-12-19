# 📋 **PLAN CHI TIẾT TRIỂN KHAI CẢI THIỆN TEST COVERAGE & WORKFLOW**

## 🎯 **MỤC TIÊU CHÍNH**
1. Bổ sung test coverage cho các flows thiếu (Deletion, Import)
2. Fix các empty test methods trong [test_wk_collaborator.py](cci:7://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:0:0-0:0)
3. Enhance E2E testing với notification verification
4. Cải thiện permission edge cases testing

---

## 📊 **PHÂN TÍCH HIỆN TRẠNG**

### ✅ **ĐÃ CÓ:**
- Flow 1: Propose & Approve (Main Workflow) ✅
- Flow 2: Rejection & Resubmission ✅  
- Flow 3: Re-update DONE Profile ✅
- Permission system refactor hoàn chỉnh ✅
- 314/314 tests pass ✅

### ❌ **THIẾU:**
- Flow 4: Deletion Workflow testing
- Flow 5: Import Workflow testing
- Empty test methods ([propose_tp](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:640:4-649:12), [propose_le](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:666:4-675:12))
- E2E notification testing
- Permission edge cases

---

## 🚀 **GIAI ĐOẠN 1: BỔ SUNG TEST COVERAGE CHO FLOWS THIẾU**

### **Task 1.1: Implement Deletion Workflow Tests**
**File:** `tests/api/test_deletion_workflow.py`

**Checklist:**
- [ ] Tạo test class `TestDeletionWorkflow`
- [ ] Test `STATE_BBT_APPROVED` → `STATE_DELETION_REQUEST_NS` (by C2/C3/C4)
- [ ] Test ROLE_TRINH_THI_LE approve deletion → `STATE_DELETION_REQUEST_BBT`
- [ ] Test ROLE_TRINH_THI_LE reject deletion → quay lại `STATE_BBT_APPROVED`
- [ ] Test ROLE_BBT approve deletion → `STATE_STOPPED`
- [ ] Test ROLE_BBT reject deletion → quay lại `STATE_BBT_APPROVED`
- [ ] Test permissions: chỉ C2/C3/C4 có thể request stop
- [ ] Test state machine transitions theo Mapping.md
- [ ] Verify email notifications cho deletion workflow

**Code Template:**
```python
@pytest.mark.asyncio
async def test_complete_deletion_workflow(self, client_with_user, db_session):
    """Test Flow 4: Complete Deletion Workflow"""
    # 1. Setup collaborator ở STATE_BBT_APPROVED
    # 2. Request deletion → verify STATE_DELETION_REQUEST_NS
    # 3. LE approve → verify STATE_DELETION_REQUEST_BBT  
    # 4. BBT approve → verify STATE_STOPPED
    # 5. Verify notifications at each step
```

### **Task 1.2: Implement Import Workflow Tests**
**File:** `tests/api/test_import_workflow.py`

**Checklist:**
- [ ] Tạo test class `TestImportWorkflow`
- [ ] Test ROLE_TRINH_THI_LE import functionality
- [ ] Test `IMPORT_DONE` → `STATE_BBT_APPROVED` directly (theo Mapping.md)
- [ ] Test department head notification after import
- [ ] Test caretaker assignment workflow
- [ ] Test permissions - chỉ ROLE_TRINH_THI_LE được import
- [ ] Test import validation và error handling
- [ ] Test import bypasses normal approval workflow
- [ ] Verify state machine: IMPORT_DONE → STATE_BBT_APPROVED

**Code Template:**
```python
@pytest.mark.asyncio
async def test_import_successful_flow(self, client_with_user, db_session):
    """Test Flow 5: Import Successful Flow"""
    # 1. Import với ROLE_TRINH_THI_LE
    # 2. Verify STATE_BBT_APPROVED
    # 3. Verify department head notification
    # 4. Test caretaker assignment
```

---

## 🔧 **GIAI ĐOẠN 2: FIX EMPTY TEST METHODS**

### **Task 2.1: Fix propose_tp method**
**File:** [tests/api/test_wk_collaborator.py](cci:7://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:0:0-0:0)

**Checklist:**
- [ ] Implement actual propose logic trong [propose_tp](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:640:4-649:12)
- [ ] Test với ROLE_TRUONG_PHONG
- [ ] Verify correct HTTP status codes
- [ ] Test permission boundaries
- [ ] Add proper assertions

**Code Fix:**
```python
async def propose_tp(self, client_with_user, updated_data, cothegui=1, collaborator_id=1):
    """Test propose functionality for Truong Phong"""
    client_with_user.headers["user-id"] = str(users["do"])
    response = await client_with_user.patch(f"/collaborator/{collaborator_id}")
    self.cothegui_asset_response(cothegui, response)
    
    # Verify state transition if successful
    if cothegui == 1:Tôi sẽ tạo một plan chi tiết để triển khai các vấn đề đã phát hiện. Dựa trên phân tích trước đó, tôi sẽ tạo một checklist đầy đủ để bổ sung test coverage và cải thiện hệ thống.

Tôi sẽ tạo plan chi tiết để triển khai cải thiện test coverage và hệ thống. Dựa trên phân tích trước đó, đây là plan đầy đủ:

# 📋 **PLAN CHI TIẾT TRIỂN KHAI CẢI THIỆN TEST COVERAGE & WORKFLOW**

## 🎯 **MỤC TIÊU CHÍNH**
1. Bổ sung test coverage cho các flows thiếu (Deletion, Import)
2. Fix các empty test methods trong [test_wk_collaborator.py](cci:7://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:0:0-0:0)
3. Enhance E2E testing với notification verification
4. Cải thiện permission edge cases testing

---

## 📊 **PHÂN TÍCH HIỆN TRẠNG**

### ✅ **ĐÃ CÓ:**
- Flow 1: Propose & Approve (Main Workflow) ✅
- Flow 2: Rejection & Resubmission ✅  
- Flow 3: Re-update DONE Profile ✅
- Permission system refactor hoàn chỉnh ✅
- 314/314 tests pass ✅

### ❌ **THIẾU:**
- Flow 4: Deletion Workflow testing
- Flow 5: Import Workflow testing
- Empty test methods ([propose_tp](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:640:4-649:12), [propose_le](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:666:4-675:12))
- E2E notification testing
- Permission edge cases

---

## 🚀 **GIAI ĐOẠN 1: BỔ SUNG TEST COVERAGE CHO FLOWS THIẾU**

### **Task 1.1: Implement Deletion Workflow Tests**
**File:** `tests/api/test_deletion_workflow.py`

**Checklist:**
- [ ] Tạo test class `TestDeletionWorkflow`
- [ ] Test `STATE_BBT_APPROVED` → `STATE_DELETION_REQUEST_NS`
- [ ] Test ROLE_TRINH_THI_LE approve deletion → `STATE_DELETION_REQUEST_BBT`
- [ ] Test ROLE_BBT approve deletion → `STATE_STOPPED`
- [ ] Test rejection scenarios trong deletion flow
- [ ] Test permissions cho từng role trong deletion workflow
- [ ] Verify email notifications cho deletion workflow

**Code Template:**
```python
@pytest.mark.asyncio
async def test_complete_deletion_workflow(self, client_with_user, db_session):
    """Test Flow 4: Complete Deletion Workflow"""
    # 1. Setup collaborator ở STATE_BBT_APPROVED
    # 2. Request deletion → verify STATE_DELETION_REQUEST_NS
    # 3. LE approve → verify STATE_DELETION_REQUEST_BBT  
    # 4. BBT approve → verify STATE_STOPPED
    # 5. Verify notifications at each step
```

### **Task 1.2: Implement Import Workflow Tests**
**File:** `tests/api/test_import_workflow.py`

**Checklist:**
- [ ] Tạo test class `TestImportWorkflow`
- [ ] Test ROLE_TRINH_THI_LE import functionality
- [ ] Test import → `STATE_BBT_APPROVED` directly
- [ ] Test department head notification after import
- [ ] Test caretaker assignment workflow
- [ ] Test permissions - chỉ ROLE_TRINH_THI_LE được import
- [ ] Test import validation và error handling

**Code Template:**
```python
@pytest.mark.asyncio
async def test_import_successful_flow(self, client_with_user, db_session):
    """Test Flow 5: Import Successful Flow"""
    # 1. Import với ROLE_TRINH_THI_LE
    # 2. Verify STATE_BBT_APPROVED
    # 3. Verify department head notification
    # 4. Test caretaker assignment
```

---

## 🔧 **GIAI ĐOẠN 2: FIX EMPTY TEST METHODS**

### **Task 2.1: Fix propose_tp method**
**File:** [tests/api/test_wk_collaborator.py](cci:7://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:0:0-0:0)

**Checklist:**
- [ ] Implement actual propose logic trong [propose_tp](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:640:4-649:12)
- [ ] Test với ROLE_TRUONG_PHONG
- [ ] Verify correct HTTP status codes
- [ ] Test permission boundaries
- [ ] Add proper assertions

**Code Fix:**
```python
async def propose_tp(self, client_with_user, updated_data, cothegui=1, collaborator_id=1):
    """Test propose functionality for Truong Phong"""
    client_with_user.headers["user-id"] = str(users["do"])
    response = await client_with_user.patch(f"/collaborator/{collaborator_id}")
    self.cothegui_asset_response(cothegui, response)
    
    # Verify state transition if successful
    if cothegui == 1:
        detail_response = await client_with_user.get(f"/collaborator/{collaborator_id}")
        assert detail_response.status_code == 200
```

### **Task 2.2: Fix propose_le method**
**File:** [tests/api/test_wk_collaborator.py](cci:7://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:0:0-0:0)

**Checklist:**
- [ ] Implement actual propose logic trong [propose_le](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:666:4-675:12)
- [ ] Test với ROLE_TRINH_THI_LE
- [ ] Verify correct HTTP status codes
- [ ] Test permission boundaries
- [ ] Add proper assertions

---

## 📧 **GIAI ĐOẠN 3: ENHANCE E2E NOTIFICATION TESTING**

### **Task 3.1: Complete Workflow với Notifications**
**File:** `tests/api/test_e2e_notifications.py`

**Checklist:**
- [ ] Tạo test class `TestE2ENotifications`
- [ ] Test complete workflow từ create → approve → notifications
- [ ] Verify email recipients cho từng step
- [ ] Verify email content và templates
- [ ] Test notification failure scenarios
- [ ] Test concurrent notification handling
- [ ] Mock email service integration testing

**Code Template:**
```python
@pytest.mark.asyncio
async def test_complete_workflow_notifications(self, client_with_user, db_session):
    """Test complete workflow với full notification verification"""
    clear_email_history()
    
    # 1. Create collaborator → verify creation notification
    # 2. TP approve → verify TP notification
    # 3. LE approve → verify LE notification  
    # 4. BBT approve → verify final notification
    # 5. Assert all email recipients và content
    
    assert get_sent_emails_count() >= 4
```

### **Task 3.2: Email Template Testing**
**File:** `tests/unit/notifications/test_email_templates.py`

**Checklist:**
- [ ] Test email template rendering
- [ ] Test template variables substitution
- [ ] Test multilingual templates (nếu có)
- [ ] Test email formatting và HTML content
- [ ] Test attachment handling (nếu có)

---

## 🛡️ **GIAI ĐOẠN 4: PERMISSION EDGE CASES TESTING**

### **Task 4.1: Permission Boundary Testing**
**File:** `tests/unit/authorization/test_permission_edge_cases.py`

**Checklist:**
- [ ] Test concurrent permission checks
- [ ] Test permission inheritance scenarios
- [ ] Test invalid state transitions
- [ ] Test role escalation attempts
- [ ] Test permission caching behavior
- [ ] Test database transaction rollback scenarios
- [ ] Test permission với expired sessions

**Code Template:**
```python
@pytest.mark.asyncio
async def test_concurrent_permission_checks(self, db_session):
    """Test concurrent permission operations"""
    # Test multiple users checking permissions simultaneously
    # Verify no race conditions
    # Test database locking behavior
```

### **Task 4.2: Authorization Service Edge Cases**
**File:** `tests/unit/authorization/test_authorization_service_edge_cases.py`

**Checklist:**
- [ ] Test `AuthorizationService` với invalid user_id
- [ ] Test permission context caching
- [ ] Test role changes mid-session
- [ ] Test database connection failures
- [ ] Test permission policy conflicts
- [ ] Test hybrid mode fallback scenarios

---

## 🔄 **GIAI ĐOẠN 5: INTEGRATION & PERFORMANCE TESTING**

### **Task 5.1: Integration Testing**
**File:** `tests/integration/test_workflow_integration.py`

**Checklist:**
- [ ] Test full workflow integration với real database
- [ ] Test middleware integration
- [ ] Test service layer integration
- [ ] Test repository layer integration
- [ ] Test external service integration (Profile Service)
- [ ] Test error propagation across layers

### **Task 5.2: Performance Testing**
**File:** `tests/performance/test_permission_performance.py`

**Checklist:**
- [ ] Benchmark permission query performance
- [ ] Test caching effectiveness
- [ ] Test concurrent user load
- [ ] Test database query optimization
- [ ] Profile memory usage
- [ ] Test response time under load

---

## 📝 **GIAI ĐOẠN 6: DOCUMENTATION & CLEANUP**

### **Task 6.1: Test Documentation**
**File:** `tests/README.md`

**Checklist:**
- [ ] Document test structure và organization
- [ ] Explain test data setup procedures
- [ ] Document mock services usage
- [ ] Create test running guidelines
- [ ] Document performance benchmarks
- [ ] Create troubleshooting guide

### **Task 6.2: Code Cleanup**

**Checklist:**
- [ ] Remove unused test utilities
- [ ] Standardize test naming conventions
- [ ] Refactor duplicate test code
- [ ] Optimize test data setup
- [ ] Clean up debug print statements
- [ ] Update test fixtures

---

## ✅ **MASTER CHECKLIST - IMPLEMENTATION ORDER**

### **Week 1: Core Flow Testing**
- [ ] **Day 1-2:** Implement Deletion Workflow Tests (Task 1.1)
- [ ] **Day 3-4:** Implement Import Workflow Tests (Task 1.2)  
- [ ] **Day 5:** Fix empty test methods (Task 2.1, 2.2)

### **Week 2: E2E & Notifications**
- [ ] **Day 1-2:** Complete E2E Notification Testing (Task 3.1)
- [ ] **Day 3:** Email Template Testing (Task 3.2)
- [ ] **Day 4-5:** Permission Edge Cases (Task 4.1, 4.2)

### **Week 3: Integration & Performance**
- [ ] **Day 1-2:** Integration Testing (Task 5.1)
- [ ] **Day 3:** Performance Testing (Task 5.2)
- [ ] **Day 4-5:** Documentation & Cleanup (Task 6.1, 6.2)

### **Final Verification:**
- [ ] All tests pass: `poetry run pytest`
- [ ] Test coverage report: `poetry run pytest --cov`
- [ ] Performance benchmarks meet requirements
- [ ] Documentation complete và up-to-date
- [ ] Code review completed
- [ ] Ready for production deployment

---

## 🎯 **SUCCESS CRITERIA**

1. **Test Coverage:** ≥ 95% line coverage
2. **Flow Coverage:** 100% của 5 flows được test
3. **Performance:** Permission queries < 100ms
4. **Reliability:** 0 flaky tests
5. **Documentation:** Complete test documentation

**Estimated Timeline:** 3 weeksTôi sẽ tạo một plan chi tiết để triển khai các vấn đề đã phát hiện. Dựa trên phân tích trước đó, tôi sẽ tạo một checklist đầy đủ để bổ sung test coverage và cải thiện hệ thống.

Tôi sẽ tạo plan chi tiết để triển khai cải thiện test coverage và hệ thống. Dựa trên phân tích trước đó, đây là plan đầy đủ:

# 📋 **PLAN CHI TIẾT TRIỂN KHAI CẢI THIỆN TEST COVERAGE & WORKFLOW**

## 🎯 **MỤC TIÊU CHÍNH**
1. Bổ sung test coverage cho các flows thiếu (Deletion, Import)
2. Fix các empty test methods trong [test_wk_collaborator.py](cci:7://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:0:0-0:0)
3. Enhance E2E testing với notification verification
4. Cải thiện permission edge cases testing

---

## 📊 **PHÂN TÍCH HIỆN TRẠNG**

### ✅ **ĐÃ CÓ:**
- Flow 1: Propose & Approve (Main Workflow) ✅
- Flow 2: Rejection & Resubmission ✅  
- Flow 3: Re-update DONE Profile ✅
- Permission system refactor hoàn chỉnh ✅
- 314/314 tests pass ✅

### ❌ **THIẾU:**
- Flow 4: Deletion Workflow testing
- Flow 5: Import Workflow testing
- Empty test methods ([propose_tp](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:640:4-649:12), [propose_le](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:666:4-675:12))
- E2E notification testing
- Permission edge cases

---

## 🚀 **GIAI ĐOẠN 1: BỔ SUNG TEST COVERAGE CHO FLOWS THIẾU**

### **Task 1.1: Implement Deletion Workflow Tests**
**File:** `tests/api/test_deletion_workflow.py`

**Checklist:**
- [ ] Tạo test class `TestDeletionWorkflow`
- [ ] Test `STATE_BBT_APPROVED` → `STATE_DELETION_REQUEST_NS`
- [ ] Test ROLE_TRINH_THI_LE approve deletion → `STATE_DELETION_REQUEST_BBT`
- [ ] Test ROLE_BBT approve deletion → `STATE_STOPPED`
- [ ] Test rejection scenarios trong deletion flow
- [ ] Test permissions cho từng role trong deletion workflow
- [ ] Verify email notifications cho deletion workflow

**Code Template:**
```python
@pytest.mark.asyncio
async def test_complete_deletion_workflow(self, client_with_user, db_session):
    """Test Flow 4: Complete Deletion Workflow"""
    # 1. Setup collaborator ở STATE_BBT_APPROVED
    # 2. Request deletion → verify STATE_DELETION_REQUEST_NS
    # 3. LE approve → verify STATE_DELETION_REQUEST_BBT  
    # 4. BBT approve → verify STATE_STOPPED
    # 5. Verify notifications at each step
```

### **Task 1.2: Implement Import Workflow Tests**
**File:** `tests/api/test_import_workflow.py`

**Checklist:**
- [ ] Tạo test class `TestImportWorkflow`
- [ ] Test ROLE_TRINH_THI_LE import functionality
- [ ] Test import → `STATE_BBT_APPROVED` directly
- [ ] Test department head notification after import
- [ ] Test caretaker assignment workflow
- [ ] Test permissions - chỉ ROLE_TRINH_THI_LE được import
- [ ] Test import validation và error handling

**Code Template:**
```python
@pytest.mark.asyncio
async def test_import_successful_flow(self, client_with_user, db_session):
    """Test Flow 5: Import Successful Flow"""
    # 1. Import với ROLE_TRINH_THI_LE
    # 2. Verify STATE_BBT_APPROVED
    # 3. Verify department head notification
    # 4. Test caretaker assignment
```

---

## 🔧 **GIAI ĐOẠN 2: FIX EMPTY TEST METHODS**

### **Task 2.1: Fix propose_tp method**
**File:** [tests/api/test_wk_collaborator.py](cci:7://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:0:0-0:0)

**Checklist:**
- [ ] Implement actual propose logic trong [propose_tp](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:640:4-649:12)
- [ ] Test với ROLE_TRUONG_PHONG
- [ ] Verify correct HTTP status codes
- [ ] Test permission boundaries
- [ ] Add proper assertions

**Code Fix:**
```python
async def propose_tp(self, client_with_user, updated_data, cothegui=1, collaborator_id=1):
    """Test propose functionality for Truong Phong"""
    client_with_user.headers["user-id"] = str(users["do"])
    response = await client_with_user.patch(f"/collaborator/{collaborator_id}")
    self.cothegui_asset_response(cothegui, response)
    
    # Verify state transition if successful
    if cothegui == 1:
        detail_response = await client_with_user.get(f"/collaborator/{collaborator_id}")
        assert detail_response.status_code == 200
```

### **Task 2.2: Fix propose_le method**
**File:** [tests/api/test_wk_collaborator.py](cci:7://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:0:0-0:0)

**Checklist:**
- [ ] Implement actual propose logic trong [propose_le](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:666:4-675:12)
- [ ] Test với ROLE_TRINH_THI_LE
- [ ] Verify correct HTTP status codes
- [ ] Test permission boundaries
- [ ] Add proper assertions

---

## 📧 **GIAI ĐOẠN 3: ENHANCE E2E NOTIFICATION TESTING**

### **Task 3.1: Complete Workflow với Notifications**
**File:** `tests/api/test_e2e_notifications.py`

**Checklist:**
- [ ] Tạo test class `TestE2ENotifications`
- [ ] Test complete workflow từ create → approve → notifications
- [ ] Verify email recipients cho từng step
- [ ] Verify email content và templates
- [ ] Test notification failure scenarios
- [ ] Test concurrent notification handling
- [ ] Mock email service integration testing

**Code Template:**
```python
@pytest.mark.asyncio
async def test_complete_workflow_notifications(self, client_with_user, db_session):
    """Test complete workflow với full notification verification"""
    clear_email_history()
    
    # 1. Create collaborator → verify creation notification
    # 2. TP approve → verify TP notification
    # 3. LE approve → verify LE notification  
    # 4. BBT approve → verify final notification
    # 5. Assert all email recipients và content
    
    assert get_sent_emails_count() >= 4
```

### **Task 3.2: Email Template Testing**
**File:** `tests/unit/notifications/test_email_templates.py`

**Checklist:**
- [ ] Test email template rendering
- [ ] Test template variables substitution
- [ ] Test multilingual templates (nếu có)
- [ ] Test email formatting và HTML content
- [ ] Test attachment handling (nếu có)

---

## 🛡️ **GIAI ĐOẠN 4: PERMISSION EDGE CASES TESTING**

### **Task 4.1: Permission Boundary Testing**
**File:** `tests/unit/authorization/test_permission_edge_cases.py`

**Checklist:**
- [ ] Test concurrent permission checks
- [ ] Test permission inheritance scenarios
- [ ] Test invalid state transitions
- [ ] Test role escalation attempts
- [ ] Test permission caching behavior
- [ ] Test database transaction rollback scenarios
- [ ] Test permission với expired sessions

**Code Template:**
```python
@pytest.mark.asyncio
async def test_concurrent_permission_checks(self, db_session):
    """Test concurrent permission operations"""
    # Test multiple users checking permissions simultaneously
    # Verify no race conditions
    # Test database locking behavior
```

### **Task 4.2: Authorization Service Edge Cases**
**File:** `tests/unit/authorization/test_authorization_service_edge_cases.py`

**Checklist:**
- [ ] Test `AuthorizationService` với invalid user_id
- [ ] Test permission context caching
- [ ] Test role changes mid-session
- [ ] Test database connection failures
- [ ] Test permission policy conflicts
- [ ] Test hybrid mode fallback scenarios

---

## 🔄 **GIAI ĐOẠN 5: INTEGRATION & PERFORMANCE TESTING**

### **Task 5.1: Integration Testing**
**File:** `tests/integration/test_workflow_integration.py`

**Checklist:**
- [ ] Test full workflow integration với real database
- [ ] Test middleware integration
- [ ] Test service layer integration
- [ ] Test repository layer integration
- [ ] Test external service integration (Profile Service)
- [ ] Test error propagation across layers

### **Task 5.2: Performance Testing**
**File:** `tests/performance/test_permission_performance.py`

**Checklist:**
- [ ] Benchmark permission query performance
- [ ] Test caching effectiveness
- [ ] Test concurrent user load
- [ ] Test database query optimization
- [ ] Profile memory usage
- [ ] Test response time under load

---

## 📝 **GIAI ĐOẠN 6: DOCUMENTATION & CLEANUP**

### **Task 6.1: Test Documentation**
**File:** `tests/README.md`

**Checklist:**
- [ ] Document test structure và organization
- [ ] Explain test data setup procedures
- [ ] Document mock services usage
- [ ] Create test running guidelines
- [ ] Document performance benchmarks
- [ ] Create troubleshooting guide

### **Task 6.2: Code Cleanup**

**Checklist:**
- [ ] Remove unused test utilities
- [ ] Standardize test naming conventions
- [ ] Refactor duplicate test code
- [ ] Optimize test data setup
- [ ] Clean up debug print statements
- [ ] Update test fixtures

---

## ✅ **MASTER CHECKLIST - IMPLEMENTATION ORDER**

### **Week 1: Core Flow Testing**
- [ ] **Day 1-2:** Implement Deletion Workflow Tests (Task 1.1)
- [ ] **Day 3-4:** Implement Import Workflow Tests (Task 1.2)  
- [ ] **Day 5:** Fix empty test methods (Task 2.1, 2.2)

### **Week 2: E2E & Notifications**
- [ ] **Day 1-2:** Complete E2E Notification Testing (Task 3.1)
- [ ] **Day 3:** Email Template Testing (Task 3.2)
- [ ] **Day 4-5:** Permission Edge Cases (Task 4.1, 4.2)

### **Week 3: Integration & Performance**
- [ ] **Day 1-2:** Integration Testing (Task 5.1)
- [ ] **Day 3:** Performance Testing (Task 5.2)
- [ ] **Day 4-5:** Documentation & Cleanup (Task 6.1, 6.2)

### **Final Verification:**
- [ ] All tests pass: `poetry run pytest`
- [ ] Test coverage report: `poetry run pytest --cov`
- [ ] Performance benchmarks meet requirements
- [ ] Documentation complete và up-to-date
- [ ] Code review completed
- [ ] Ready for production deployment

---

## 🎯 **SUCCESS CRITERIA**

1. **Test Coverage:** ≥ 95% line coverage
2. **Flow Coverage:** 100% của 5 flows được test
3. **Performance:** Permission queries < 100ms
4. **Reliability:** 0 flaky tests
5. **Documentation:** Complete test documentation

**Estimated Timeline:** 3 weeks
**Resources Required:** 1 senior developer + 1 QA engineer
**Risk Level:** Low (có fallback mechanisms)

Plan này sẽ đảm bảo hệ thống có test coverage đầy đủ và sẵn sàng cho production!
**Resources Required:** 1 senior developer + 1 QA engineer
**Risk Level:** Low (có fallback mechanisms)

Plan này sẽ đảm bảo hệ thống có test coverage đầy đủ và sẵn sàng cho production!
        detail_response = await client_with_user.get(f"/collaborator/{collaborator_id}")
        assert detail_response.status_code == 200
```

### **Task 2.2: Fix propose_le method**
**File:** [tests/api/test_wk_collaborator.py](cci:7://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:0:0-0:0)

**Checklist:**
- [ ] Implement actual propose logic trong [propose_le](cci:1://file:///var/www/collaborator-be/tests/api/test_wk_collaborator.py:666:4-675:12)
- [ ] Test với ROLE_TRINH_THI_LE
- [ ] Verify correct HTTP status codes
- [ ] Test permission boundaries
- [ ] Add proper assertions

---

## 📧 **GIAI ĐOẠN 3: ENHANCE E2E NOTIFICATION TESTING**

### **Task 3.1: Complete Workflow với Notifications**
**File:** `tests/api/test_e2e_notifications.py`

**Checklist:**
- [ ] Tạo test class `TestE2ENotifications`
- [ ] Test complete workflow từ create → approve → notifications
- [ ] Verify email recipients cho từng step
- [ ] Verify email content và templates
- [ ] Test notification failure scenarios
- [ ] Test concurrent notification handling
- [ ] Mock email service integration testing

**Code Template:**
```python
@pytest.mark.asyncio
async def test_complete_workflow_notifications(self, client_with_user, db_session):
    """Test complete workflow với full notification verification"""
    clear_email_history()
    
    # 1. Create collaborator → verify creation notification
    # 2. TP approve → verify TP notification
    # 3. LE approve → verify LE notification  
    # 4. BBT approve → verify final notification
    # 5. Assert all email recipients và content
    
    assert get_sent_emails_count() >= 4
```

### **Task 3.2: Email Template Testing**
**File:** `tests/unit/notifications/test_email_templates.py`

**Checklist:**
- [ ] Test email template rendering
- [ ] Test template variables substitution
- [ ] Test multilingual templates (nếu có)
- [ ] Test email formatting và HTML content
- [ ] Test attachment handling (nếu có)

---

## 🛡️ **GIAI ĐOẠN 4: PERMISSION EDGE CASES TESTING**

### **Task 4.1: Permission Boundary Testing**
**File:** `tests/unit/authorization/test_permission_edge_cases.py`

**Checklist:**
- [ ] Test concurrent permission checks
- [ ] Test permission inheritance scenarios
- [ ] Test invalid state transitions (theo Mapping.md state machine)
- [ ] Test role escalation attempts
- [ ] Test permission caching behavior
- [ ] Test database transaction rollback scenarios
- [ ] Test permission với expired sessions
- [ ] Test state machine violations (ví dụ: ROLE_ANYONE approve từ STATE_NEW)
- [ ] Test enum mapping consistency (WorkflowEnum vs RoleEnum)
- [ ] Test edge cases cho re-update clone mechanism

**Code Template:**
```python
@pytest.mark.asyncio
async def test_concurrent_permission_checks(self, db_session):
    """Test concurrent permission operations"""
    # Test multiple users checking permissions simultaneously
    # Verify no race conditions
    # Test database locking behavior
```

### **Task 4.2: Authorization Service Edge Cases**
**File:** `tests/unit/authorization/test_authorization_service_edge_cases.py`

**Checklist:**
- [ ] Test `AuthorizationService` với invalid user_id
- [ ] Test permission context caching
- [ ] Test role changes mid-session
- [ ] Test database connection failures
- [ ] Test permission policy conflicts
- [ ] Test hybrid mode fallback scenarios

### **Task 4.3: State Machine Compliance Testing**
**File:** `tests/unit/workflow/test_state_machine_compliance.py`

**Checklist:**
- [ ] Tạo test class `TestStateMachineCompliance`
- [ ] Test tất cả state transitions trong Mapping.md
- [ ] Verify enum consistency: `WorkflowEnum` vs `RoleEnum`
- [ ] Test invalid transitions bị reject đúng cách
- [ ] Test role permissions theo từng state
- [ ] Test clone mechanism cho re-update workflow
- [ ] Validate state machine integrity
- [ ] Test concurrent state transitions

**Code Template:**
```python
@pytest.mark.parametrize("current_state,actor,action,expected_next_state", [
    ("STATE_NEW", "ROLE_TRUONG_PHONG", "approve", "STATE_TRUONG_PHONG_APPROVED"),
    ("STATE_NEW", "ROLE_TRUONG_PHONG", "reject", "STATE_REJECTED"),
    # ... tất cả combinations từ Mapping.md
])
async def test_state_machine_transitions(self, current_state, actor, action, expected_next_state):
    """Test all valid state transitions from Mapping.md"""
    # Implement state machine validation logic
```

---

## 🔄 **GIAI ĐOẠN 5: INTEGRATION & PERFORMANCE TESTING**

### **Task 5.1: Integration Testing**
**File:** `tests/integration/test_workflow_integration.py`

**Checklist:**
- [ ] Test full workflow integration với real database
- [ ] Test middleware integration
- [ ] Test service layer integration
- [ ] Test repository layer integration
- [ ] Test external service integration (Profile Service)
- [ ] Test error propagation across layers

### **Task 5.2: Performance Testing**
**File:** `tests/performance/test_permission_performance.py`

**Checklist:**
- [ ] Benchmark permission query performance
- [ ] Test caching effectiveness
- [ ] Test concurrent user load
- [ ] Test database query optimization
- [ ] Profile memory usage
- [ ] Test response time under load

---

## 📝 **GIAI ĐOẠN 6: DOCUMENTATION & CLEANUP**

### **Task 6.1: Test Documentation**
**File:** `tests/README.md`

**Checklist:**
- [ ] Document test structure và organization
- [ ] Explain test data setup procedures
- [ ] Document mock services usage
- [ ] Create test running guidelines
- [ ] Document performance benchmarks
- [ ] Create troubleshooting guide

### **Task 6.2: Code Cleanup**

**Checklist:**
- [ ] Remove unused test utilities
- [ ] Standardize test naming conventions
- [ ] Refactor duplicate test code
- [ ] Optimize test data setup
- [ ] Clean up debug print statements
- [ ] Update test fixtures

---

## ✅ **MASTER CHECKLIST - IMPLEMENTATION ORDER**

### **Week 1: Core Flow Testing**
- [ ] **Day 1-2:** Implement Deletion Workflow Tests (Task 1.1)
- [ ] **Day 3-4:** Implement Import Workflow Tests (Task 1.2)  
- [ ] **Day 5:** Fix empty test methods (Task 2.1, 2.2)

### **Week 2: E2E & Notifications**
- [ ] **Day 1-2:** Complete E2E Notification Testing (Task 3.1)
- [ ] **Day 3:** Email Template Testing (Task 3.2)
- [ ] **Day 4:** Permission Edge Cases (Task 4.1, 4.2)
- [ ] **Day 5:** State Machine Compliance Testing (Task 4.3)

### **Week 3: Integration & Performance**
- [ ] **Day 1-2:** Integration Testing (Task 5.1)
- [ ] **Day 3:** Performance Testing (Task 5.2)
- [ ] **Day 4-5:** Documentation & Cleanup (Task 6.1, 6.2)

### **Final Verification:**
- [ ] All tests pass: `poetry run pytest`
- [ ] Test coverage report: `poetry run pytest --cov`
- [ ] Performance benchmarks meet requirements
- [ ] Documentation complete và up-to-date
- [ ] Code review completed
- [ ] Ready for production deployment

---

## 🎯 **SUCCESS CRITERIA**

1. **Test Coverage:** ≥ 95% line coverage
2. **Flow Coverage:** 100% của 5 flows được test (bao gồm rejection paths)
3. **State Machine Coverage:** 100% state transitions trong Mapping.md được test
4. **Performance:** Permission queries < 100ms
5. **Reliability:** 0 flaky tests
6. **Enum Consistency:** WorkflowEnum và RoleEnum mapping 100% accurate
7. **Documentation:** Complete test documentation

**Estimated Timeline:** 3 weeks
**Resources Required:** 1 senior developer + 1 QA engineer
**Risk Level:** Low (có fallback mechanisms)

Plan này sẽ đảm bảo hệ thống có test coverage đầy đủ và sẵn sàng cho production!