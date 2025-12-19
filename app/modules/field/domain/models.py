from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from cores.component.sqlalchemy import Base

if TYPE_CHECKING:
    from app.modules.collaborator.domain.models import Collaborator
    from app.modules.field_group.domain.models import FieldGroup

# association_table = Table(
#     'collaborator_field', Base.metadata,
#     Column('collaborator_id', Integer, ForeignKey('collaborator.id')),
#     Column('field_id', Integer, ForeignKey('collaborative_field.id')),
#     Column('other_content', String(255), nullable=True)
# )


class AssociationField(Base):
    __tablename__ = "collaborator_field"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    collaborator_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("collaborator.id"), primary_key=True, nullable=False
    )
    field_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("collaborative_field.id"), primary_key=True, nullable=False
    )
    other_content: Mapped[str | None] = mapped_column(String(255), nullable=True)

    collaborator: Mapped["Collaborator"] = relationship(
        "Collaborator", backref="collaborator_associations"
    )
    field: Mapped["CollaborativeField"] = relationship(
        "CollaborativeField", backref="field_associations"
    )


class CollaborativeField(Base):
    __tablename__ = "collaborative_field"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    field: Mapped[str | None] = mapped_column(String(128), nullable=True)
    star: Mapped[str | None] = mapped_column(String(128), nullable=True)

    field_group_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("field_group.id"), nullable=True
    )

    field_group: Mapped[Optional["FieldGroup"]] = relationship(
        "FieldGroup", back_populates="fields", uselist=False
    )
    collaborators: Mapped[list["Collaborator"]] = relationship(
        "Collaborator",
        secondary="collaborator_field",
        back_populates="fields",
        uselist=True,
    )
    # extra_data = association_proxy('collaborators', 'other_content')
    # extra_data = association_proxy("collaborators", "other_content")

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
