import asyncio
import logging
import os
import sys

sys.path.append(os.getcwd())

from sqlalchemy.future import select
from app.core.models import db_helper, User
from app.auth.utils import hash_password

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def create_superuser(username: str, password: str):
    async with db_helper.session_factory() as session:
        result = await session.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        if user:
            logger.info(f"User '{username}' already exists. Skipping creation.")
            return
        new_user = User(
            username=username,
            password=hash_password(password)
        )
        session.add(new_user)
        await session.commit()
        logger.info(f"Superuser '{username}' created successfully.")

if __name__ == "__main__":
    admin_user = os.getenv("ADMIN_USERNAME", "admin")
    admin_pass = os.getenv("ADMIN_PASSWORD", "admin")
    asyncio.run(create_superuser(admin_user, admin_pass))
