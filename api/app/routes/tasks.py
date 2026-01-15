from fastapi.responses import FileResponse
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth.utils import decode_jwt
from app.core import TaskService
from app.core import TaskManager
from app.core.manager import download_file
from app.core import Converter
from app.core import settings
from app.core.exceptions import InvalidFileFormat, TaskRuntimeError
from pydantic import BaseModel
from typing import List
from datetime import datetime
from typing import Optional
import os
import logging

router = APIRouter()
task_service = TaskService()
task_manager = TaskManager()
http_bearer = HTTPBearer()

UPLOADS_DIR = settings.api.uploads_dir
TZ = settings.api.tz
EXPECTED_FORMATS = settings.api.expected_formats

class TaskResponse(BaseModel):
    task_id: str
    name: str
    description: str
    status: str
    created_at: datetime
    updated_at: datetime
    file_link: str | None = None
    transcribed: bool
    transcription_link: str | None = None


class SearchResponse(BaseModel):
    chunk: str
    task_id: str


# Функция для проверки токена и получения пользователя
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(http_bearer),
):
    token = credentials.credentials
    try:
        user = decode_jwt(token)  # Расшифровка токена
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


# POST /tasks/link - Загрузка файла по ссылке
@router.post("/tasks/link", response_model=None)
async def upload_file_by_link(
    name: Optional[str],
    description: Optional[str],
    link: str,
    user: dict = Depends(get_current_user)  # Проверка токена
):
    try:
        await task_manager.add_task(task_data={
            "name": name,
            "description": description,
            "file_link": link
        })
        logging.info("File link sended to task manager")
        return {"message": "Task successfully created"}
    except InvalidFileFormat as e:
        logging.error(f"Invalid file format: {e}")
        raise HTTPException(
            status_code=400,
            detail=str(e)  # Используем сообщение из исключения
        )
    except TaskRuntimeError as e:
        logging.error(f"Error during file conversion: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)  # Используем сообщение из исключения
        )
    except Exception as e:
        logging.error(f"Error during file download or processing: {e}")
        raise HTTPException(
            status_code=500,
            detail="Произошла ошибка при загрузке или обработке файла"
        )


# POST /tasks/file - Загрузка файла
@router.post("/tasks/file", response_model=None)
async def upload_file(
    name: Optional[str],
    description: Optional[str],
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user)  # Проверка токена
):
    logging.info(f"Received file: {file.filename}")
    logging.info(f"File content type: {file.content_type}")
    try:
        await task_manager.add_task(task_data={
            "name": name,
            "description": description,
            "file": file
        })
        logging.info("File successfully passed to task manager")
        return {"message": "Task successfully created"}
    except InvalidFileFormat as e:
        logging.error(f"Invalid file format: {e}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except TaskRuntimeError as e:
        logging.error(f"Error during file conversion: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    except Exception as e:
        logging.error(f"Error during file upload: {e}")
        raise HTTPException(
            status_code=500,
            detail="Неизвестная ошибка сервера"
        )


# POST /tasks/{task_id}/restart - Перезапуск задачи по ID
@router.post("/tasks/{task_id}/restart", response_model=TaskResponse)
async def restart_task(
    task_id: str,
    user: dict = Depends(get_current_user)  # Используем проверку токена
):
    task = await task_service.get_by_task_id(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    if task.transcribed:
        await task_manager.queue_task(task=task, task_data={'file_path': "don't need it in this case"})
        return task 
     
    if not task.file_link:
        raise HTTPException(
            status_code=400, 
            detail="Task has no transcription and mediafile to process. Better to delete it and send a new one"
        )

    try:
        uploaded_file = await download_file(link=task.file_link)
        file_path = Converter.convert_file(uploaded_file)
    except InvalidFileFormat as e:
        logging.error(f"Invalid file format: {e}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except TaskRuntimeError as e:
        logging.error(f"Error during file conversion: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    except Exception as e:
        logging.error(f"Error during file upload: {e}")
        raise HTTPException(
            status_code=500,
            detail="Неизвестная ошибка сервера"
        )
    else:
        await task_manager.queue_task(task=task, task_data={'file_path': file_path})

    return task

# GET /tasks - Получение всех задач
@router.get("/tasks", response_model=List[TaskResponse])
async def get_all_tasks(user: dict = Depends(get_current_user)):
    tasks = await task_service.get_all()
    return tasks


# POST /tasks - Получение всех задач
@router.post("/tasks", response_model=List[TaskResponse])
async def get_tasks_in_range(
        page: int,
        amount: int,
        user: dict = Depends(get_current_user)):
    tasks = await task_service.get_all_in_range(page=page, amount=amount)
    return tasks


# GET /tasks - Получение списка выполняемых задач
@router.get("/tasks/status", response_model=List[dict])
async def get_queue_status(user: dict = Depends(get_current_user)):
    """Возвращает список задач в очереди."""
    try:
        tasks_in_queue = await task_manager.get_status()
        return tasks_in_queue
    except Exception as e:
        logging.error(f"Error fetching task queue status: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch task queue status"
        )


# GET /tasks/{task_id} - Получение задачи по ID
@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    user: dict = Depends(get_current_user)  # Используем проверку токена
):
    task = await task_service.get_by_task_id(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


# GET /tasks/transcription/{task_id} - Получение текста транскрипции
@router.get("/tasks/transcription/{task_id}", response_class=FileResponse)
async def get_transcription(
    task_id: str,
    user: dict = Depends(get_current_user)  # Проверка токена
):
    # Получение задачи из базы данных
    task = await task_service.get_by_task_id(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Проверяем, существует ли файл транскрипции
    transcription_file_path = task.transcription_link
    if not transcription_file_path or not os.path.exists(
            transcription_file_path):
        raise HTTPException(
            status_code=404,
            detail="Transcription file not found. The task might still be in progress"
        )
    transcription_file = transcription_file_path.split("/")[-1]

    # Возвращаем файл транскрипции
    return FileResponse(
        transcription_file_path,
        media_type="text/plain",
        filename=transcription_file
    )


# GET /{folder}/{date}/{filename} - Получение текста транскрипции
@router.get("/{folder}/{date}/{filename}", response_class=FileResponse)
async def download_transcription(
    folder: str,
    date: str,
    filename: str,
    user: dict = Depends(get_current_user)  # Проверка токена
):
    # Полный путь к файлу
    transcription_path = os.path.join(folder, date, filename)
    transcription_filename = filename
    logging.debug("GET Transcription: Got parameters \n"
                  f"transcription_path: {transcription_path} \n"
                  f"transcription_filename: {transcription_filename}")
    # Проверяем, существует ли файл
    if not os.path.exists(transcription_path):
        raise HTTPException(
            status_code=404,
            detail="Transcription file not found"
        )

    # Проверяем, является ли запрошенный файл внутри папки transcriptions
    abs_transcription_path = os.path.abspath(transcription_path)
    abs_transcriptions_dir = os.path.abspath("transcriptions")
    logging.debug("GET Transcription: Absolute parameters \n"
                  f"abs_transcription_path: {abs_transcription_path} \n"
                  f"abs_transcriptions_dir: {abs_transcriptions_dir}")
    if not abs_transcription_path.startswith(abs_transcriptions_dir):
        raise HTTPException(
            status_code=400,
            detail="Invalid file path"
        )

    # Возвращаем файл
    return FileResponse(
        transcription_path,
        media_type="text/plain",
        filename=transcription_filename
    )


# DELETE /tasks/{task_id}
@router.delete("/tasks/{task_id}", response_model=TaskResponse)
async def delete_task(
    task_id: str,
    user: dict = Depends(get_current_user)  # Проверка токена
):
    task = await task_service.delete_by_task_id(task_id)
    return task
