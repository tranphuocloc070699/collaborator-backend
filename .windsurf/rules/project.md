---
trigger: manual
---

---
type: "always_apply"
---

# 🚀 BACKEND DEVELOPMENT RULES - FASTAPI + SQLALCHEMY ASYNC V2 + PYDANTIC V2

## 📋 QUY TẮC CƠ BẢN

### 1. Ngôn ngữ và Phản hồi
- **Luôn luôn phản hồi bằng tiếng Việt** trừ khi được yêu cầu "Enhance prompt" (dùng tiếng Anh)
- **Tools Preference**: Sử dụng resolve-library-id và get-library-docs để research tài liệu

### 2. Kiến trúc Service
```
app/
├── v1/routers/          # API routes theo version
├── services/            # Business logic layer (ser_*.py)
├── db_models/           # SQLAlchemy models
├── handlers/            # Chain of Responsibility pattern
├── strategies/          # Strategy pattern implementations
├── depends/             # Dependency injection
└── enums/               # Enum definitions

cores/
├── databases/           # Database connections & helpers
├── schemas/             # Pydantic schemas
├── repositories/        # Data access layer
├── services/            # Core business services
├── patterns/            # Design patterns
└── middlewares/         # Custom middlewares
```

---
type: "always_apply"
---

## 🔧 SQLALCHEMY ASYNC V2 BEST PRACTICES

### 1. Database Connection Pattern
```python
# cores/databases/async_connection_v2.py
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

async def create_async_engine_mysql():
    engine = create_async_engine(
        f'mysql+aiomysql://{username}:{password}@{host}/{database}?charset=utf8mb4',
        echo=False,
        poolclass=NullPool,
        isolation_level="READ UNCOMMITTED"
    )
    return engine

async def get_db():
    engine = await create_async_engine_mysql()
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
```

### 2. Repository Pattern với Async
```python
# cores/repositories/base_repository.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from typing import Generic, TypeVar, Optional, List

T = TypeVar('T')

class BaseRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model: type[T]):
        self.session = session
        self.model = model
    
    async def get_by_id(self, id: int, options: list = None) -> Optional[T]:
        query = select(self.model).where(self.model.id == id)
        if options:
            query = query.options(*options)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def create(self, obj_in: dict) -> T:
        db_obj = self.model(**obj_in)
        self.session.add(db_obj)
        await self.session.flush()  # Để lấy ID ngay lập tức
        await self.session.refresh(db_obj)
        return db_obj
```

### 3. Eager Loading - QUAN TRỌNG
```python
# ✅ ĐÚNG: Sử dụng selectinload cho relationships
from sqlalchemy.orm import selectinload

# Single relationship
collaborator = await session.get(
    Collaborator, 
    collaborator_id, 
    options=[selectinload(Collaborator.profile)]
)

# Multiple relationships
collaborator = await session.get(
    Collaborator,
    collaborator_id,
    options=[
        selectinload(Collaborator.profile),
        selectinload(Collaborator.followers),
        selectinload(Collaborator.department)
    ]
)

# ❌ SAI: Lazy loading sau khi commit
collaborator = await session.get(Collaborator, collaborator_id)
await session.commit()
# Lỗi MissingGreenlet khi access collaborator.profile
```

### 4. Transaction Management
```python
# ✅ ĐÚNG: Sử dụng transaction context manager
async with async_db_session.begin() as session:
    # Tất cả operations trong block này là 1 transaction
    collaborator = await collaborator_service.create(data)
    profile = await profile_service.create(profile_data)
    # Auto commit nếu không có exception
    # Auto rollback nếu có exception

# Batch processing cho large datasets
async def batch_process(data_list: list, batch_size: int = 100):
    for i in range(0, len(data_list), batch_size):
        batch = data_list[i:i + batch_size]
        async with async_db_session.begin() as session:
            for item in batch:
                await service.create(session, item)
```

---
type: "always_apply"
---

## 📝 PYDANTIC V2 SCHEMAS

### 1. Base Schema Setup
```python
# cores/schemas/base.py
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class BaseSchema(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        use_enum_values=True,
        str_strip_whitespace=True
    )

class BaseResponse(BaseSchema):
    id: int
    createdAt: datetime
    updatedAt: datetime
    isActive: bool

class BaseCreate(BaseSchema):
    pass

class BaseUpdate(BaseSchema):
    pass
```

### 2. CamelCase Convention - BẮT BUỘC
```python
# ✅ ĐÚNG: Sử dụng CamelCase cho API
class CollaboratorResponse(BaseResponse):
    fullName: str
    emailAddress: Optional[str] = None
    phoneNumber: Optional[str] = None
    departmentId: int
    positionId: int
    
class CollaboratorCreate(BaseCreate):
    fullName: str
    emailAddress: Optional[str] = None
    phoneNumber: Optional[str] = None
    departmentId: int
    positionId: int

# ❌ SAI: snake_case
class CollaboratorWrong(BaseSchema):
    full_name: str  # Sai!
    email_address: str  # Sai!
```

### 3. Field Validators v2
```python
from pydantic import field_validator, model_validator
from typing import Self

class CollaboratorCreate(BaseCreate):
    fullName: str
    emailAddress: Optional[str] = None
    phoneNumber: Optional[str] = None
    
    @field_validator('emailAddress')
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        if v and '@' not in v:
            raise ValueError('Email không hợp lệ')
        return v
    
    @field_validator('phoneNumber')
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v and not v.isdigit():
            raise ValueError('Số điện thoại chỉ được chứa số')
        return v
    
    @model_validator(mode='after')
    def validate_contact_info(self) -> Self:
        if not self.emailAddress and not self.phoneNumber:
            raise ValueError('Phải có ít nhất email hoặc số điện thoại')
        return self
```

---
type: "always_apply"
---

## 🏗️ SERVICE LAYER PATTERNS

### 1. Chain of Responsibility Pattern
```python
# app/handlers/base_handler.py
from abc import ABC, abstractmethod
from typing import Any, Optional

class BaseHandler(ABC):
    def __init__(self):
        self._next_handler: Optional[BaseHandler] = None
    
    def set_next(self, handler: 'BaseHandler') -> 'BaseHandler':
        self._next_handler = handler
        return handler
    
    @abstractmethod
    async def handle(self, request: Any) -> Any:
        if self._next_handler:
            return await self._next_handler.handle(request)
        return None

# app/handlers/collaborator_handler.py
class ValidCollaboratorHandler(BaseHandler):
    async def handle(self, request: dict) -> dict:
        if not request.get('fullName'):
            raise ValueError('Tên không được để trống')
        return await super().handle(request)

class TypeValidationHandler(BaseHandler):
    async def handle(self, request: dict) -> dict:
        if 'departmentId' in request and not isinstance(request['departmentId'], int):
            raise TypeError('Department ID phải là số nguyên')
        return await super().handle(request)
```

### 2. Service Implementation
```python
# app/services/ser_collaborator.py
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from cores.databases.async_connection_v2 import get_db

class CollaboratorService:
    def __init__(self, db: AsyncSession = Depends(get_db)):
        self.db = db
    
    def build_handler(self, handlers: list) -> BaseHandler:
        """Kết nối các handler với nhau để tạo thành một chuỗi xử lý."""
        if not handlers:
            return None
        
        root = handlers[0]
        current = root
        for handler in handlers[1:]:
            current = current.set_next(handler)
        return root
    
    async def create_collaborator(self, data: dict) -> dict:
        """Tạo cộng tác viên mới với chain of responsibility."""
        handlers = [
            ValidCollaboratorHandler(),
            TypeValidationHandler(),
            CommitDatabaseHandler(self.db)
        ]
        
        handler_chain = self.build_handler(handlers)
        result = await handler_chain.handle(data)
        return result
```

### 3. Strategy Pattern
```python
# app/strategies/collaborator_strategy.py
from abc import ABC, abstractmethod

class BaseStrategy(ABC):
    @abstractmethod
    async def execute(self, data: Any) -> Any:
        pass

class CreateCollaboratorStrategy(BaseStrategy):
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def execute(self, data: dict) -> dict:
        # Implementation for creating collaborator
        pass

# Strategy Factory
class CollaboratorStrategyFactory:
    @staticmethod
    def get_strategy(action: str, db: AsyncSession) -> BaseStrategy:
        strategies = {
            'create': CreateCollaboratorStrategy(db),
            'update': UpdateCollaboratorStrategy(db),
        }
        
        if action not in strategies:
            raise ValueError(f'Không hỗ trợ action: {action}')
        
        return strategies[action]
```

---
type: "always_apply"
---

## 🔍 DEBUG VÀ MONITORING

### 1. Logging Setup
```python
# cores/logging.py
import logging
from cores.configs.api_configs import Config

logging.basicConfig(
    level=logging.DEBUG if Config.APP_DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

debug_logger = logging.getLogger("debug")
api_logger = logging.getLogger("api")
db_logger = logging.getLogger("database")
```

### 2. Debug Best Practices
```python
# Trong test - kiểm tra response trực tiếp
response = await client.post("/api/collaborators", json=payload)
debug_logger.debug(f"Response: {response.json()}")  # Xem response trước khi assert
assert response.status_code == 200

# Trong service - debug tại các điểm quan trọng
async def create_collaborator(self, data: dict):
    debug_logger.debug(f"Input data: {data}")
    
    # Database operation
    result = await self.repository.create(data)
    debug_logger.debug(f"Created collaborator: {result.id}")
    
    return result
```

### 3. Error Handling
```python
# cores/exceptions/custom_exceptions.py
class CollaboratorException(Exception):
    """Base exception cho Collaborator service."""
    pass

class CollaboratorNotFound(CollaboratorException):
    """Exception khi không tìm thấy cộng tác viên."""
    pass

# Trong API router
@router.post("/", response_model=CollaboratorResponse)
async def create_collaborator(
    collaborator_data: CollaboratorCreate,
    service: CollaboratorService = Depends()
):
    try:
        result = await service.create_collaborator(collaborator_data.model_dump())
        return CollaboratorResponse.model_validate(result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        debug_logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server nội bộ")
```

---
type: "always_apply"
---

## 🧪 TESTING PATTERNS

### 1. Test Setup với AsyncSession
```python
# tests/conftest.py
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from httpx import AsyncClient
from app.main import app

@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///./test.db", echo=False)
    async_session = sessionmaker(engi