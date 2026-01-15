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

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    f"http://{HOST}",
    f"http://{HOST}:{PORT}",
    "http://127.0.0.1",
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transcribe_router)
app.include_router(auth_router)


async def create_first_user():
    async with db_helper.session_factory() as session:
        result = await session.execute(select(User).where(User.username == "admin"))
        user = result.scalar_one_or_none()

        if not user:
            user = User(
                username="admin",
                password=hash_password("admin")
            )
            session.add(user)
            await session.commit()
            print("First user created.")
        else:
            print("Admin user already exists.")


if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.api.host_ip,
                port=int(settings.api.port_api), reload=True)
