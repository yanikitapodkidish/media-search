from typing import AsyncGenerator
from asyncio import current_task

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
    async_scoped_session,
)

from app.core.config import settings


class DatabaseHelper:
    """
    Вспомогательный класс для работы с асинхронной базой данных через SQLAlchemy.
    Позволяет создавать движок, фабрику сессий и управлять скоупированными сессиями.
    """

    def __init__(self, url: str, echo: bool = False):
        """
        Инициализирует подключение к базе данных.

        :param url: Строка подключения к базе данных.
        :param echo: Флаг вывода SQL-запросов в лог, по умолчанию False.
        """
        self.engine = create_async_engine(
            url=url,
            echo=echo,
        )
        self.session_factory = async_sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
        )

    def get_scoped_session(self):
        """
        Создаёт и возвращает скоупированную асинхронную сессию.

        :return: Объект `async_scoped_session`, привязанный к текущей задаче.
        """
        session = async_scoped_session(
            session_factory=self.session_factory,
            scopefunc=current_task,
        )
        return session

    async def session_dependency(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Генератор зависимостей FastAPI для получения сессии.
        Создаёт новую сессию для запроса, затем закрывает её.

        :yield: Асинхронная сессия `AsyncSession`.
        """
        async with self.session_factory() as session:
            yield session
            await session.close()

    async def scoped_session_dependency(
            self) -> AsyncGenerator[AsyncSession, None]:
        """
        Генератор зависимостей FastAPI для получения скоупированной сессии.
        Позволяет переиспользовать сессию в пределах одной асинхронной задачи.

        :yield: Асинхронная сессия `AsyncSession`.
        """
        # session = self.get_scoped_session()
        # yield session
        # await session.close()
        session = self.get_scoped_session()
        try:
            yield session
        finally:
            session.remove()


db_helper = DatabaseHelper(
    url=settings.db.url,
    echo=settings.db.echo,
)
