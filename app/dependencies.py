from typing import Annotated, Any, AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.depends.authorization import (
    get_collaborator_authorization_adapter,
    get_collaborator_policy,
    get_department_policy,
    get_workflow_policy,
)
from app.depends.factory import Employee, create_employee
from app.modules.authorization.application.adapter import (
    CollaboratorAuthorizationAdapter,
)
from app.modules.authorization.application.policies import DepartmentPolicy
from app.infrastructure.unit_of_work import (
    UnitOfWork,
    UowDep,
    get_session_factory,
    get_uow,
)

# from app.modules.collaborator.application.service import CollaboratorService  # TODO: Fix imports
from app.modules.collaborator.application.collaborator_association_service import (
    CollaboratorCareModeService,
    CollaboratorContentService,
    CollaboratorFieldService,
)
from app.modules.collaborator.application.service import CollaboratorService
from app.modules.department.application.service import DepartmentService
from app.modules.position.application.service import PositionService
from cores.component.sqlalchemy import get_db
from cores.events.event_bus import EventBus, RabbitMQEventBus
from cores.events.interfaces import IEventPublisher
from cores.events.publisher import OutboxEventPublisher

DbSession = Annotated[AsyncSession, Depends(get_db)]


def get_event_bus() -> EventBus:
    return RabbitMQEventBus()


async def get_publisher(
    factory: Any = Depends(get_session_factory),
) -> AsyncGenerator[IEventPublisher, None]:
    """Dependency provider cho OutboxEventPublisher."""
    publisher = OutboxEventPublisher(session_factory=factory)
    async with publisher.session_scope() as session:
        yield publisher
        # Commit session của publisher sau khi request hoàn thành
        await session.commit()


# Alias cho Publisher
PublisherDep = Annotated[IEventPublisher, Depends(get_publisher)]


async def get_collaborator_service(
    uow: UowDep,
    authz_adapter: CollaboratorAuthorizationAdapter = Depends(
        get_collaborator_authorization_adapter
    ),
) -> CollaboratorService:
    from cores.repository.rpc.noti import RPCNotificationRepository

    service = CollaboratorService(
        uow,
        authz_adapter=authz_adapter,
    )
    # Inject notification service cho production
    service.noti_service = await RPCNotificationRepository()._initialize()
    return service


CollaboratorServiceDep = Annotated[
    CollaboratorService, Depends(get_collaborator_service)
]


def get_department_service(
    uow: UowDep, 
    employee: Employee = Depends(create_employee),
    department_policy: DepartmentPolicy | None = Depends(get_department_policy, use_cache=False)
) -> DepartmentService:
    return DepartmentService(uow, employee, department_policy)


DepartmentServiceDep = Annotated[DepartmentService, Depends(get_department_service)]


def get_collaborator_field_service(
    uow: UowDep,
) -> CollaboratorFieldService:
    return CollaboratorFieldService(uow)


CollaboratorFieldServiceDep = Annotated[
    CollaboratorFieldService, Depends(get_collaborator_field_service)
]


def get_collaborator_care_mode_service(
    uow: UowDep,
) -> CollaboratorCareModeService:
    return CollaboratorCareModeService(uow)


CollaboratorCareModeServiceDep = Annotated[
    CollaboratorCareModeService, Depends(get_collaborator_care_mode_service)
]


def get_collaborator_content_service(
    uow: UnitOfWork = Depends(get_uow),
) -> CollaboratorContentService:
    return CollaboratorContentService(uow)


CollaboratorContentServiceDep = Annotated[
    CollaboratorContentService, Depends(get_collaborator_content_service)
]


def get_position_service(
    uow: UowDep, employee: Employee = Depends(create_employee)
) -> PositionService:
    return PositionService(uow, employee)


PositionServiceDep = Annotated[PositionService, Depends(get_position_service)]
