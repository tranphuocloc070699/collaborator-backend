
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from cores.component.sqlalchemy import Base


class Position(Base):
    __tablename__ = "position"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str | None] = mapped_column(String(255))
    identifier: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # collaborators = relationship('Collaborator', back_populates='position', uselist=True)
