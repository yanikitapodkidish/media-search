from fastapi import UploadFile, HTTPException
from app.core import Converter
from datetime import datetime
import os
import aiofiles
import httpx
from app.core import settings
import asyncio
import logging
from app.core.models import Task, TaskStatus
from app.core.exceptions import TaskRuntimeError
from app.core import TaskService

UPLOADS_DIR = settings.api.uploads_dir

task_service = TaskService()


class TaskManager:
    """
    Класс для управления задачами, реализующий очередь FIFO (First In, First Out).
    Управляет добавлением, хранением и обработкой задач в асинхронном режиме.
    """

    def __init__(self):
        """
        Инициализация менеджера задач.
        Создаётся асинхронная очередь и флаг для отслеживания состояния обработки.
        """
        self.queue = asyncio.Queue()
        self.is_processing = False
        self.processing_id = None

    async def get_status(self) -> list[dict[str, str]]:
        """
        Получение статуса очереди задач.

        :return: Список словарей с task_id и их статусом.
        """
        tasks_in_queue = list(self.queue._queue)
        task_queue = [
            {"task_id": task_id, "status": "created"}
            for task_id, _ in tasks_in_queue
        ]
        if self.is_processing:
            task_queue.append({
                "task_id": self.processing_id,
                "status": "processing"
            })
        return task_queue

    async def add_task(self, task_data: dict) -> Task:
        """
        Добавление новой задачи в очередь.

        :param task_data: Данные задачи, включая имя, описание и файл или ссылку на него.
        :return: Объект созданной задачи.
        """
        file_link = task_data.get("file_link")
        file = task_data.get("file")
        try:
            uploaded_file = await download_file(link=file_link) if file_link else await save_file(file=file)
            file_path = await asyncio.to_thread(Converter.convert_file, uploaded_file)
        except:
            logging.error(f'Error happened while saving file in manager.add_task()')
        else:
            name = task_data.get("name")
            description = task_data.get("description")
            task = await task_service.create(
                name=name,
                description=description,
                file_link=file_link if file_link else None
            )
            task_data["file_path"] = file_path
            await self.queue_task(task=task, task_data=task_data)
            return task

    async def queue_task(self, task: Task, task_data: dict) -> None:
        """
        Добавляет задачу в очередь обработки.

        :param task: Объект задачи.
        :param task_data: Дополнительные данные задачи.
        :return: Обновлённый объект задачи со статусом `QUEUED`.
        """
        await self.queue.put((task.task_id, task_data))
        task.status = TaskStatus.QUEUED
        asyncio.create_task(self.process_queue())


    async def process_queue(self):
        """
        Обрабатывает задачи из очереди в порядке FIFO.
        Работает до тех пор, пока в очереди есть задачи.
        Может работать только один экземпляр этой функции одновременно.
        """
        if self.is_processing:
            return

        self.is_processing = True
        while not self.queue.empty():
            task_id, task_data = await self.queue.get()
            self.processing_id = task_id
            try:
                # Вызов функции обработки транскрипции
                await self.process_task(task_id=task_id, task_data=task_data)
            except Exception as e:
                logging.error(f"Error processing task {task_id}: {e}")
            finally:
                self.queue.task_done()
                self.processing_id = None

        self.is_processing = False

    async def process_task(self, task_id: str, task_data: dict):
        """
        Выполняет обработку конкретной задачи.

        :param task_id: Идентификатор задачи.
        :param task_data: Данные задачи.
        """
        await task_service.process_task(task_id, task_data["file_path"])

def generate_path(file_name: str) -> str:
    """
    Функция для генерации пути сохранения файла по его названию.

    :param file_name: Название файла.
    :return: Путь к файлу (куда нужно сохранять).
    """
    os.makedirs(UPLOADS_DIR, exist_ok=True)
    file_name = file_name.split('?')[0].replace("%20", "_")
    timestamp = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
    file_path = os.path.join(
        UPLOADS_DIR,
        f'{file_name.rsplit(".", 1)[0]}_{timestamp}.{file_name.rsplit(".")[-1]}'
    )
    return file_path

# Загрузка файла по ссылке
async def download_file(link: str) -> str:
    """
    Функция по загрузке файла по ссылке.
    
    :param link: Ссылка на файл для загрузки.
    :return: Путь к скачанному файлу (в исходном формате).
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(link)
            if response.status_code != 200: raise
    except Exception as e:
        raise TaskRuntimeError(
            message='Не удалось скачать файл по ссылке'
        )
    else:
        file_path = generate_path(file_name=link.split('/')[-1])
        async with aiofiles.open(file_path, 'wb') as out_file:
            await out_file.write(response.content)
        return file_path


async def save_file(file: UploadFile) -> str:
    """
    Сохраняет UploadFile на диске сервера
    
    :param file: UploadFile объект с файлом
    :return: Путь к файлу на сервере.
    """
    try:
        file_path = generate_path(file.filename)
        async with aiofiles.open(file_path, 'wb') as out_file:
            while chunk := await file.read(1024 * 1024):
                await out_file.write(chunk)
    except Exception as e:
        logging.error(f"Error saving file: {e}")
        raise TaskRuntimeError(
            message='Произошла ошибка при сохранении файла'
        )
    else:
        return file_path
    

