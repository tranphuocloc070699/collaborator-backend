from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, Integer, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from cores.component.sqlalchemy import Base

if TYPE_CHECKING:
    from app.modules.collaborator.domain.models import Collaborator
    from app.modules.department.domain.models import Department


class CollaboratorFollower(Base):
    __tablename__ = "collaborator_follower"
    collaborator_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("collaborator.id"), primary_key=True, nullable=False
    )
    profile_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("profile.id"), primary_key=True, nullable=False
    )
    collaborator: Mapped["Collaborator"] = relationship()
    profile: Mapped["Profile"] = relationship()


class Profile(Base):
    __tablename__ = "profile"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str | None] = mapped_column(String(255))
    gender: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    pro_dep_pos: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    dep_pos: Mapped[dict | None] = mapped_column(JSON, nullable=True)


    departments: Mapped[list["Department"]] = relationship(
        "Department", back_populates="banbientap", uselist=True
    )

    collaborators: Mapped[list["Collaborator"]] = relationship(
        "Collaborator",
        secondary="collaborator_follower",
        back_populates="followers",
        uselist=True,
    )
    proposer_collaborators: Mapped[list["Collaborator"]] = relationship(
        "Collaborator", back_populates="proposer", uselist=True
    )
