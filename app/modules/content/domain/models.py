from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from cores.component.sqlalchemy import Base

if TYPE_CHECKING:
    from app.modules.collaborator.domain.models import Collaborator


# association_table = Table(
#     'collaborator_content', Base.metadata,
#     Column('collaborator_id', Integer, ForeignKey('collaborator.id')),
#     Column('content_id', Integer, ForeignKey('collaborative_content.id')),
#     Column('other_content', String(255), nullable=True)
# )
class AssociationContent(Base):
    __tablename__ = "collaborator_content"
    collaborator_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("collaborator.id"), primary_key=True, nullable=False
    )
    content_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("collaborative_content.id"),
        primary_key=True,
        nullable=False,
    )
    other_content: Mapped[str | None] = mapped_column(String(255), nullable=True)

    collaborator: Mapped["Collaborator"] = relationship()
    content: Mapped["CollaborativeContent"] = relationship()


class CollaborativeContent(Base):
    __tablename__ = "collaborative_content"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    content: Mapped[str | None] = mapped_column(String(128), nullable=True)

    collaborators: Mapped[list["Collaborator"]] = relationship(
        "Collaborator",
        secondary="collaborator_content",
        back_populates="contents",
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
