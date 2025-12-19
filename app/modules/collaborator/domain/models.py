# from .mdl_collaborative_content import association_table
# from .mdl_collaborative_field import association_table as field_association_table
# from .mdl_care_mode import association_table as care_mode_association_table
from datetime import date, datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
)
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.shared.enums.collaborator_enum import CollaboratorEnum
from cores.component.sqlalchemy import Base

if TYPE_CHECKING:
    from app.modules.care_mode.domain.models import AssociationCareMode, CareMode
    from app.modules.collaborator_type.domain.models import CollaboratorType
    from app.modules.content.domain.models import (
        AssociationContent,
        CollaborativeContent,
    )
    from app.modules.department.domain.models import Department
    from app.modules.field.domain.models import AssociationField, CollaborativeField
    from app.modules.profile.domain.models import CollaboratorFollower, Profile
    from app.modules.transfer.domain.models import Transfer


class Collaborator(Base):
    __tablename__ = "collaborator"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # follower_id: Mapped[Optional[int]] = mapped_column(ForeignKey('profile.id'), nullable=True)
    type_id: Mapped[int | None] = mapped_column(
        ForeignKey("collaborator_type.id"), nullable=True
    )
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("collaborator.id"), nullable=True
    )
    identification_card: Mapped[str | None] = mapped_column(String(20))
    tax: Mapped[str | None] = mapped_column(String(30))
    # proposer_id: Mapped[Optional[int]] = mapped_column(nullable=True)
    proposer_id: Mapped[int | None] = mapped_column(
        ForeignKey("profile.id"), nullable=True
    )
    proposer_full_name: Mapped[str | None] = mapped_column(
        String(100), nullable=True, index=True
    )
    proposer_dep_id: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    avatar: Mapped[str | None] = mapped_column(String(255), nullable=True)
    full_name: Mapped[str | None] = mapped_column(
        String(100), nullable=True, index=True
    )
    pen_name: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    title: Mapped[str | None] = mapped_column(String(100), nullable=True)
    gender: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    # pro_dep_pos: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("department.id"), nullable=True
    )
    collaborator_department: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    collaborator_position: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    # position_id: Mapped[Optional[int]] = mapped_column(ForeignKey('position.id'), nullable=True)
    workplace: Mapped[str | None] = mapped_column(String(128), nullable=True)
    birth_day: Mapped[date | None] = mapped_column(Date, nullable=True)
    resident: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    email: Mapped[str | None] = mapped_column(String(128), nullable=True)
    other_social: Mapped[str | None] = mapped_column(String(255), nullable=True)
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    bank_branch: Mapped[str | None] = mapped_column(String(255), nullable=True)
    bank_account: Mapped[str | None] = mapped_column(String(255), nullable=True)
    interest: Mapped[str | None] = mapped_column(String(255), nullable=True)
    state: Mapped[str | None] = mapped_column(
        String(50), nullable=True, default=CollaboratorEnum.STATE_PROPOSED
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    cooperation_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    editor: Mapped[str | None] = mapped_column(String(100), nullable=True)
    reject_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    deletion_step_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    secret: Mapped[str | None] = mapped_column(String(100), nullable=True)
    type: Mapped[Optional["CollaboratorType"]] = relationship(
        back_populates="collaborators", uselist=False
    )
    # fields = Column(JSON, nullable=True)
    # contents = Column(JSON, nullable=True)
    # care_modes = Column(JSON, nullable=True)
    department: Mapped[Optional["Department"]] = relationship(
        back_populates="collaborators", uselist=False
    )
    proposer: Mapped[Optional["Profile"]] = relationship(
        back_populates="proposer_collaborators", uselist=False
    )
    # position = relationship('Position', back_populates='collaborators', uselist=False)

    fields: Mapped[list["CollaborativeField"]] = relationship(
        secondary="collaborator_field",
        back_populates="collaborators",
        uselist=True,
    )
    association_fields: Mapped[list["AssociationField"]] = relationship(uselist=True)

    contents: Mapped[list["CollaborativeContent"]] = relationship(
        secondary="collaborator_content",
        back_populates="collaborators",
        uselist=True,
    )
    association_contents: Mapped[list["AssociationContent"]] = relationship(
        uselist=True
    )

    care_modes: Mapped[list["CareMode"]] = relationship(
        secondary="collaborator_care_mode",
        back_populates="collaborators",
        uselist=True,
    )
    association_care_modes: Mapped[list["AssociationCareMode"]] = relationship(
        uselist=True
    )

    followers: Mapped[list["Profile"]] = relationship(
        secondary="collaborator_follower",
        back_populates="collaborators",
        uselist=True,
    )
    collaborator_followers: Mapped[list["CollaboratorFollower"]] = relationship(
        uselist=True
    )

    transfers: Mapped[list["Transfer"]] = relationship(
        back_populates="collaborator", uselist=True
    )

    # parent = relationship('Collaborator', remote_side=[id])
    # clone = relationship('Collaborator', back_populates='parent', uselist=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    @hybrid_property
    def active(self):
        return self.deleted_at == None
