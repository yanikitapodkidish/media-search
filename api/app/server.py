import locale
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # Импортируем CORS middleware
import uvicorn
from app.routes.tasks import router as transcribe_router
from app.routes.auth import router as auth_router
from app.core.models import Base, db_helper, User
from app.core.config import settings

from sqlalchemy.future import select
from app.auth.utils import hash_password

import os
import logging

logging.basicConfig(level=logging.DEBUG)

HOST = settings.api.host_ip
PORT = settings.api.port_web


logging.info(sys.getdefaultencoding())  # Должно быть 'utf-8'
logging.info(locale.getpreferredencoding())  # Должно быть 'UTF-8'

# Настройки CORS
origins = [
    f"http://{HOST}",  # Разрешаем запросы с локального хоста
    # Если клиент работает на другом порту (например, React/Next.js)
    f"http://{HOST}:{PORT}",
    "http://127.0.0.1",  # Альтернативный локальный адрес
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        logging.info(f"Working directory: {os.getcwd()}")
        async with db_helper.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            await conn.commit()
            logging.info("Tables created successfully.")
            await create_first_user()
            logging.info("First user created successfully.")
        yield
    except Exception as e:
        print(f"Error initializing the database: {e}")
        raise
    finally:
        await db_helper.engine.dispose()


app = FastAPI(lifespan=lifespan)

# Настраиваем CORS middleware
app.add_middleware(
    CORSMiddleware,
    # Список разрешённых источников // нужно прописать origins, сейчас стоит
    # ["*"]
    allow_origins=["*"],
    allow_credentials=True,  # Разрешаем передачу cookie/заголовков авторизации
    allow_methods=["*"],  # Разрешаем все HTTP-методы
    allow_headers=["*"],  # Разрешаем все заголовки
)

app.include_router(transcribe_router)
app.include_router(auth_router)


async def create_first_user():
    # Проверяем, существует ли уже пользователь с именем "admin"
    async with db_helper.session_factory() as session:
        result = await session.execute(select(User).where(User.username == "admin"))
        user = result.scalar_one_or_none()

        if not user:
            # Создаем пользователя, если его нет
            user = User(
                username="admin",
                password=hash_password("admin")  # Хешируем пароль "admin"
            )
            session.add(user)
            await session.commit()
            print("First user created.")

        else:
            print("Admin user already exists.")

        result = await session.execute(select(User).where(User.username == "user"))
        user = result.scalar_one_or_none()

        if not user:
            # Создаем пользователя, если его нет
            user = User(
                username="user",
                password=hash_password("12345678")  # Хешируем пароль "admin"
            )
            session.add(user)
            await session.commit()
            print("First user created.")

        else:
            print("Admin user already exists.")


if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.api.host_ip,
                port=int(settings.api.port_api), reload=True)
