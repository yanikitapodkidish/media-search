from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import timedelta

from app.core import settings
from app.core.models import db_helper
from app.core.models import User
from app.auth import utils as auth_utils
import jwt

http_bearer = HTTPBearer()  # Используем HTTPBearer для токенов

router = APIRouter()


async def get_user_by_username(session: AsyncSession, username: str):
    """Вспомогательная функция для получения пользователя по username"""
    result = await session.execute(select(User).where(User.username == username))
    return result.scalars().first()


@router.post("/login")
async def login(
    username: str,
    password: str,
    session: AsyncSession = Depends(db_helper.session_dependency),
):
    """POST /login - Логин и получение JWT токена"""
    # Поиск пользователя в базе данных
    user = await get_user_by_username(session, username)
    if not user or not auth_utils.validate_password(password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    if not user.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    # Создание JWT токена
    access_token = auth_utils.encode_jwt(
        payload={"sub": user.username},
        expire_timedelta=timedelta(
            minutes=settings.auth_jwt.access_token_expire_minutes
        ),
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/protected")
async def protected_route(
    credentials: HTTPAuthorizationCredentials = Depends(http_bearer),
    session: AsyncSession = Depends(db_helper.session_dependency),
):
    """GET /protected - Пример защищенного эндпоинта"""
    # Получение токена из заголовка Authorization
    token = credentials.credentials

    # Декодирование токена и проверка валидности
    try:
        payload = auth_utils.decode_jwt(token)
        username: str = str(payload.get("sub"))
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    # Проверка существования пользователя в базе
    user = await get_user_by_username(session, username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    if not user.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    # Возвращаем защищенный ресурс
    return {"msg": f"Hello, {user.username}. You have access to this protected route."}
