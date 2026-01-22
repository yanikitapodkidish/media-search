from typing import Optional, ClassVar
from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, String, Text, DateTime, Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base
from app.core.config import settings


def now_moscow():
    """Функция для получения текущего времени в часовом поясе 'Europe/Moscow'."""
    tz = settings.api.tz
    return datetime.now(tz).replace(tzinfo=None)


class TaskStatus(str, Enum):
    CREATED = "created"
    QUEUED = "queued"
    PROCESSING = "processing"
    CANCELED = "canceled"
    FAILED = "failed"
    TRANSCRIBED = "transcribed"
    COMPLETED = "completed"


class Task(Base):
    __tablename__: ClassVar[str] = "tasks"

    # Уникальный идентификатор задачи
    task_id: Mapped[str] = mapped_column(
        String,
        index=True,
        nullable=False,
        unique=True
    )
    # Заголовок карточки протокола
    name: Mapped[Optional[str]] = mapped_column(
        String,
        nullable=True
    )
    # Описание карточки протокола
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    # Статус задачи
    status: Mapped[TaskStatus] = mapped_column(
        SqlEnum(
            TaskStatus,
            name='taskstatus',
            create_type=False
        ),
        default=TaskStatus.CREATED,
        nullable=False
    )
    # Ссылка на медиафайл на сервере
    file_link: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    # По этому флагу определяется тип перезапуска задачи
    transcribed: Mapped[Optional[bool]] = mapped_column(
        Boolean,
        default=False
    )
    # Ссылка на файл протокола на сервере
    transcription_link: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    # Дата создания
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=now_moscow,
        nullable=False
    )
    # Дата обновления
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=now_moscow,
        onupdate=now_moscow,
        nullable=False
    )
