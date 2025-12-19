## **📋 Migration Plan Hoàn Chỉnh với Checklist**

### **🎯 Tổng quan Migration Strategy**

```mermaid
graph TD
    A[Current State: JSON Columns + Local Profile] --> B[Phase 1: Preparation]
    B --> C[Phase 2: Gradual Migration]
    C --> D[Phase 3: Cleanup]
    D --> E[Final State: RPC Only + No Local Profile]
    
    B --> F[Rollback Plan]
    C --> F
    D --> F
    
    style A fill:#ff6b6b
    style E fill:#51cf66
    style F fill:#ffd43b
```

### **📅 Phase 1: Chuẩn bị (1-2 tuần)**

#### **1.1. Audit toàn bộ codebase**
- [ ] Tìm tất cả file sử dụng `Profile` model
- [ ] Tìm tất cả JSON column queries (`pro_dep_pos`, `dep_pos`)
- [ ] Tìm tất cả business logic phụ thuộc vào local profile data
- [ ] Document tất cả dependencies

#### **1.2. Tối ưu RPC Client**
- [ ] Implement retry mechanism với exponential backoff
- [ ] Add timeout handling (5s cho normal calls, 10s cho search)
- [ ] Implement circuit breaker pattern
- [ ] Add request/response logging

#### **1.3. Caching Strategy**
- [ ] Redis cache cho profile data (TTL: 10 phút)
- [ ] Memory cache cho frequently accessed profiles
- [ ] Cache warming strategy
- [ ] Cache invalidation khi profile service update

#### **1.4. Integration Tests**
- [ ] Test RPC client với mock profile service
- [ ] Test error scenarios (timeout, 5xx errors)
- [ ] Test caching behavior
- [ ] Performance benchmark tests

#### **1.5. Monitoring & Alerting**
- [ ] Setup metrics cho RPC call latency
- [ ] Error rate monitoring
- [ ] Profile service health checks
- [ ] Alert khi error rate > 5%

#### **1.6. Feature Flags**
- [ ] Tạo feature flags cho từng module
- [ ] Implement gradual rollout mechanism
- [ ] A/B testing setup

### **📅 Phase 2: Migration Graduelle (3-4 tuần)**

#### **2.1. Migrate CollaboratorService**
```mermaid
graph LR
    A[CollaboratorService] --> B[Replace Profile queries with RPC]
    B --> C[Update get_receiver_ids_by_current_step_id]
    C --> D[Update assign_follower method]
    D --> E[Test và validate]
```

- [ ] Replace tất cả `Profile` model calls với `ProxyProfileRepository`
- [ ] Update `get_receiver_ids_by_current_step_id` method
- [ ] Update `assign_follower` method
- [ ] Test với feature flag enabled

#### **2.2. Migrate DepartmentService**
- [ ] Update `_validate_pro_id` method
- [ ] Update `assign_department_in_charge` method
- [ ] Test BBT permission validation qua RPC

#### **2.3. Migrate Repository Layer**
- [ ] Update `ProfileRepository.get_list_banbientap`
- [ ] Update tất cả JSON queries trong repositories
- [ ] Test tương thích MySQL/SQLite

#### **2.4. Update Business Logic**
- [ ] Update tất cả service methods sử dụng profile data
- [ ] Update permission checks
- [ ] Update notification logic

#### **2.5. Testing từng Module**
- [ ] Unit tests cho từng migrated module
- [ ] Integration tests với profile service
- [ ] Performance testing
- [ ] Load testing

#### **2.6. Performance Optimization**
- [ ] Optimize RPC call batching
- [ ] Implement lazy loading cho profile data
- [ ] Database query optimization

### **📅 Phase 3: Cleanup (1 tuần)**

#### **3.1. Database Cleanup**
- [ ] Backup database trước khi cleanup
- [ ] Xóa bảng `profile` 
- [ ] Xóa các JSON columns (`pro_dep_pos`, `dep_pos`)
- [ ] Xóa bảng `profile_dep_position` và `collaborator_pen_name`

#### **3.2. Code Cleanup**
- [ ] Xóa `app/utils/db_utils.py`
- [ ] Xóa JSON utility functions
- [ ] Xóa migration scripts không cần thiết
- [ ] Clean up unused imports

#### **3.3. Documentation**
- [ ] Update API documentation
- [ ] Update architecture docs
- [ ] Update deployment guides
- [ ] Update troubleshooting guides

#### **3.4. Final Testing**
- [ ] End-to-end testing
- [ ] Performance regression testing
- [ ] Security testing
- [ ] User acceptance testing

#### **3.5. Production Deployment**
- [ ] Deploy với monitoring enabled
- [ ] Gradual rollout (10% → 50% → 100%)
- [ ] Monitor metrics trong 24h đầu
- [ ] Hotfix nếu có issues

### **🔄 Rollback Plan**

#### **4.1. Rollback Scripts**
- [ ] Automated rollback scripts
- [ ] Database restore procedures
- [ ] Code rollback procedures

#### **4.2. Rollback Criteria**
- [ ] Error rate > 5% trong 5 phút
- [ ] RPC call latency > 10s
- [ ] Profile service unavailable > 1 phút
- [ ] User complaints về performance

#### **4.3. Rollback Procedures**
- [ ] Immediate rollback nếu critical issues
- [ ] Gradual rollback nếu performance issues
- [ ] Communication plan cho users

### **📊 Monitoring & Validation**

#### **5.1. Metrics Dashboard**
```mermaid
graph TD
    A[RPC Call Metrics] --> B[Latency]
    A --> C[Error Rate]
    A --> D[Throughput]
    B --> E[Alert nếu >5s]
    C --> F[Alert nếu >5%]
    D --> G[Monitor trends]
```

#### **5.2. Data Consistency Checks**
- [ ] Periodic data validation
- [ ] Cross-service data consistency
- [ ] Audit logs cho data changes

#### **5.3. Performance Monitoring**
- [ ] Response time tracking
- [ ] Database performance
- [ ] Memory usage monitoring
- [ ] CPU usage monitoring

#### **5.4. Business Metrics**
- [ ] User satisfaction scores
- [ ] Feature usage analytics
- [ ] Error impact analysis

### **⚡ Quick Wins (Có thể làm ngay)**

1. **Enable RPC Client**: Bật `ProxyProfileRepository` làm default
2. **Add Monitoring**: Setup metrics cho RPC calls
3. **Feature Flags**: Implement cho gradual migration
4. **Caching**: Optimize Redis cache cho profile data

### **🎯 Success Criteria**

- ✅ **Performance**: RPC calls < 2s average
- ✅ **Reliability**: Error rate < 1%
- ✅ **Scalability**: Handle 1000+ concurrent users
- ✅ **Maintainability**: Code complexity giảm 30%
- ✅ **User Experience**: No degradation in UX

**Thời gian dự kiến**: 5-7 tuần  
**Risk level**: Medium  
**Business impact**: High (cải thiện architecture)  
**Rollback time**: < 30 phút
