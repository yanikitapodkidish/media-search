from typing import ClassVar
from sqlalchemy import Integer, String, Boolean, LargeBinary
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base


class User(Base):
    __tablename__: ClassVar[str] = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    username: Mapped[str] = mapped_column(
        String,
        index=True,
        nullable=False
    )
    # Здесь будет храниться хешированный пароль
    password: Mapped[bytes] = mapped_column(
        LargeBinary,
        nullable=False
    )
    active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
