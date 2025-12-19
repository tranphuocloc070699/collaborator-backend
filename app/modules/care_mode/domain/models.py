from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import SMALLINT, DateTime, ForeignKey, Integer, String
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from cores.component.sqlalchemy import Base

if TYPE_CHECKING:
    from app.modules.care_mode_group.domain.models import (
        CareModeGroup as _CareModeGroup,  # noqa: F401
        CareModeGroupsCareMode as _CareModeGroupsCareMode,  # noqa: F401
    )
    from app.modules.collaborator.domain.models import Collaborator  # noqa: F401

# association_table = Table(
#     'collaborator_care_mode', Base.metadata,
#     Column('collaborator_id', Integer, ForeignKey('collaborator.id')),
#     Column('care_mode_id', Integer, ForeignKey('care_mode.id')),
#     Column('other_content', String(255), nullable=True)
# )


class AssociationCareMode(Base):
    __tablename__ = "collaborator_care_mode"
    collaborator_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("collaborator.id"), primary_key=True, nullable=False
    )
    care_mode_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("care_mode.id"), primary_key=True, nullable=False
    )
    other_content: Mapped[str | None] = mapped_column(String(255), nullable=True)

    collaborator: Mapped["Collaborator"] = relationship()
    care_mode: Mapped["CareMode"] = relationship()


class CareMode(Base):
    __tablename__ = "care_mode"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mode: Mapped[str | None] = mapped_column(String(128), nullable=True)
    parent_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("care_mode.id"), nullable=True
    )
    index: Mapped[int | None] = mapped_column(SMALLINT, nullable=True)

    collaborators: Mapped[list["Collaborator"]] = relationship(
        secondary="collaborator_care_mode",
        back_populates="care_modes",
        uselist=True,
    )
    parent: Mapped[Optional["CareMode"]] = relationship(remote_side=[id])

    caremode_groups: Mapped[list["CareModeGroup"]] = relationship(
        "CareModeGroup",
        secondary="caremode_group_caremode",
        back_populates="caremodes",
        uselist=True,
    )

    caremode_group_associations: Mapped[list["CareModeGroupsCareMode"]] = relationship(
        "CareModeGroupsCareMode",
        back_populates="caremode",
        uselist=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    @hybrid_property
    def active(self):
        return self.deleted_at == None
