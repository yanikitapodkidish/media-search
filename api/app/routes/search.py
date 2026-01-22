from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth.utils import decode_jwt
from app.core import TaskService
from pydantic import BaseModel
from typing import List

router = APIRouter()
task_service = TaskService()
http_bearer = HTTPBearer()

class SearchResponse(BaseModel):
    chunk: str
    task_id: str

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(http_bearer),
):
    token = credentials.credentials
    try:
        user = decode_jwt(token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    return user

@router.post("/tasks/search", response_model=List[SearchResponse])
async def get_search_results(
    search_str: str,
    user: dict = Depends(get_current_user)
):
    search_results = await task_service.search(search_str=search_str)
    return search_results
