from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, declared_attr


class Base(DeclarativeBase):
    """
    Базовый класс для декларативного описания моделей SQLAlchemy.
    Автоматически определяет имя таблицы и содержит базовый идентификатор.
    """

    # Указывает, что класс является абстрактным и не создаёт отдельную таблицу.
    __abstract__ = True

    @declared_attr.directive
    def __tablename__(cls) -> str:
        """
        Автоматически задаёт имя таблицы на основе имени класса модели.
        Например, для класса `User` таблица будет названа `users`.

        :return: Название таблицы в нижнем регистре с "s" на конце.
        """
        return f"{cls.__name__.lower()}s"

    id: Mapped[int] = mapped_column(primary_key=True)
    """
    Уникальный идентификатор записи в таблице.
    Определяется как первичный ключ.
    """
