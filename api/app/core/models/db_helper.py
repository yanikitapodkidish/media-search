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
    
    Пример использования:
        ```python
        # Создание helper'а
        db_helper = DatabaseHelper(url="postgresql+asyncpg://user:pass@localhost/db")
        
        # В FastAPI endpoint
        @app.get("/items")
        async def get_items(session: AsyncSession = Depends(db_helper.session_dependency)):
            result = await session.execute(select(Item))
            return result.scalars().all()
        ```
    """


    def __init__(self, url: str, echo: bool = False):
        """
        Инициализирует подключение к базе данных с настройками пула соединений.


        :param url: Строка подключения к базе данных (например, 
            'postgresql+asyncpg://user:password@host:port/database').
        :param echo: Флаг вывода SQL-запросов в лог, по умолчанию False.
            Полезен для отладки, но не рекомендуется в production.
        
        Параметры engine:
            - pool_pre_ping: Проверяет соединение перед использованием командой "SELECT 1".
              Автоматически переподключается при обнаружении разрывов соединения.
            - pool_size: Количество постоянных соединений в пуле (5 соединений).
              Соединения создаются по требованию при конкурентном использовании.
            - max_overflow: Максимальное количество дополнительных временных соединений (10).
              При возврате в пул эти соединения закрываются. Итого максимум: 5 + 10 = 15.
        
        Параметры session_factory:
            - autoflush: False - изменения не отправляются автоматически перед запросами.
              Требуется явный вызов session.flush() для отправки изменений.
            - autocommit: False - транзакции требуют явного commit().
              Обеспечивает ACID-гарантии и откат при ошибках.
            - expire_on_commit: False - объекты остаются доступными после commit без 
              повторного запроса к БД. Критично для асинхронных операций.
        """
        self.engine = create_async_engine(
            url=url,
            echo=echo,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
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
        
        Использует asyncio.current_task() как scopefunc для изоляции сессий
        между конкурентными асинхронными задачами. Каждая Task получает свою
        собственную сессию из внутреннего словаря, что обеспечивает context-local
        безопасность в асинхронной среде.


        :return: Объект `async_scoped_session`, привязанный к текущей задаче.
            При вызове из разных asyncio Task будут возвращаться разные экземпляры сессий.
        
        Примечание:
            Для корректной работы необходимо вызывать session.remove() после использования,
            чтобы очистить сессию из внутреннего registry.
        """
        session = async_scoped_session(
            session_factory=self.session_factory,
            scopefunc=current_task,
        )
        return session


    async def session_dependency(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Генератор зависимостей FastAPI для получения обычной сессии.
        Создаёт новую независимую сессию для каждого HTTP-запроса, затем закрывает её.
        
        Рекомендуется использовать для простых случаев, где не требуется переиспользование
        сессии между несколькими операциями в рамках одного запроса.


        :yield: Асинхронная сессия `AsyncSession`.
            Автоматически закрывается после завершения работы endpoint'а.
        
        Пример использования:
            ```python
            @app.post("/users")
            async def create_user(
                user: UserCreate,
                session: AsyncSession = Depends(db_helper.session_dependency)
            ):
                db_user = User(**user.dict())
                session.add(db_user)
                await session.commit()
                return db_user
            ```
        """
        async with self.session_factory() as session:
            yield session
            await session.close()


    async def scoped_session_dependency(
            self) -> AsyncGenerator[AsyncSession, None]:
        """
        Генератор зависимостей FastAPI для получения скоупированной сессии.
        Позволяет переиспользовать одну и ту же сессию в пределах одной асинхронной задачи
        (Task), что полезно при множественных вызовах БД в рамках одного HTTP-запроса.
        
        В отличие от session_dependency(), эта сессия привязана к текущему asyncio.Task
        и может быть переиспользована при повторных вызовах этого dependency.


        :yield: Асинхронная сессия `AsyncSession`.
            Автоматически удаляется из registry через session.remove() после использования.
        
        Пример использования:
            ```python
            @app.put("/orders/{order_id}")
            async def update_order(
                order_id: int,
                session: AsyncSession = Depends(db_helper.scoped_session_dependency)
            ):
                # Множественные операции с БД используют одну сессию
                order = await session.get(Order, order_id)
                items = await session.execute(select(Item).where(Item.order_id == order_id))
                # ... дополнительные операции
                await session.commit()
                return order
            ```
        
        Примечание:
            session.remove() очищает сессию из внутреннего registry, но не закрывает соединение
            с БД - оно возвращается в connection pool для повторного использования.
        """
        session = self.get_scoped_session()
        try:
            yield session
        finally:
            await session.remove()



db_helper = DatabaseHelper(
    url=settings.db.url,
    echo=settings.db.echo,
)
