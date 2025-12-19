from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from cores.component.sqlalchemy import Base

if TYPE_CHECKING:
    from app.modules.collaborator.domain.models import Collaborator


class Transfer(Base):
    __tablename__ = "transfer"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    collaborator_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("collaborator.id"), nullable=False
    )
    type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    from_item: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    to_item: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    step_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    next_step_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    from_target_id: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    to_target: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    before_state: Mapped[str | None] = mapped_column(String(20), nullable=True)
    after_state: Mapped[str | None] = mapped_column(String(20), nullable=True)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    collaborator: Mapped["Collaborator"] = relationship(
        "Collaborator", back_populates="transfers", uselist=False
    )
