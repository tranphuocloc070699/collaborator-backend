from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from cores.component.sqlalchemy import Base


class CareModeGroupsCareMode(Base):
    __tablename__ = "caremode_group_caremode"
    caremode_group_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("caremode_group.id"), primary_key=True, nullable=False
    )
    caremode_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("care_mode.id"), primary_key=True, nullable=False
    )

    caremode_group: Mapped["CareModeGroup"] = relationship(
        "CareModeGroup", back_populates="caremode_group_associations"
    )
    caremode: Mapped["CareMode"] = relationship(
        "CareMode", back_populates="caremode_group_associations"
    )


class CareModeGroup(Base):
    __tablename__ = "caremode_group"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str | None] = mapped_column(String(255))

    caremodes: Mapped[list["CareMode"]] = relationship(
        "CareMode",
        secondary="caremode_group_caremode",
        back_populates="caremode_groups",
        uselist=True,
    )

    caremode_group_associations: Mapped[list["CareModeGroupsCareMode"]] = relationship(
        "CareModeGroupsCareMode",
        back_populates="caremode_group",
        uselist=True,
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    deleted_at: Mapped[DateTime | None] = mapped_column(DateTime, nullable=True)

    @hybrid_property
    def active(self) -> bool:
        return self.deleted_at == None
