# Aggregator for SQLAlchemy models to ensure Base.metadata is fully populated in tests
# IMPORTANT: Do not define any models here. Only import model modules so they are registered with Base.

# Core domain models across modules
from app.modules.authorization.domain.models import (  # noqa: F401
    Permission as AuthPermission,
    ProfileRole,
    Role as AuthRole,
    RolePermission,
)
from app.modules.care_mode.domain.models import (  # noqa: F401
    AssociationCareMode,
    CareMode,
)
from app.modules.care_mode_group.domain.models import (
    CareModeGroup,  # noqa: F401
    CareModeGroupsCareMode,  # noqa: F401
)
from app.modules.collaborator.domain.models import Collaborator  # noqa: F401
from app.modules.collaborator_type.domain.models import CollaboratorType  # noqa: F401
from app.modules.content.domain.models import (  # noqa: F401
    AssociationContent,
    CollaborativeContent,
)
from app.modules.department.domain.models import Department  # noqa: F401
from app.modules.field.domain.models import (  # noqa: F401
    AssociationField,
    CollaborativeField,
)
from app.modules.field_group.domain.models import FieldGroup  # noqa: F401
from app.modules.position.domain.models import Position  # noqa: F401
from app.modules.profile.domain.models import (  # noqa: F401
    CollaboratorFollower,
    Profile,
)
from app.modules.transfer.domain.models import Transfer  # noqa: F401
from cores.outbox.models import OutboxEvent  # noqa: F401

# Explicitly export imported models to satisfy static analyzers (e.g., vulture)
__all__ = [
    "AssociationCareMode",
    "CareMode",
    "CareModeGroup",
    "CareModeGroupsCareMode",
    "Collaborator",
    "CollaboratorType",
    "AssociationContent",
    "CollaborativeContent",
    "Department",
    "AssociationField",
    "CollaborativeField",
    "FieldGroup",
    "Position",
    "CollaboratorFollower",
    "Profile",
    "Transfer",
    "OutboxEvent",
    "AuthPermission",
    "AuthRole",
    "RolePermission",
    "ProfileRole",
]
