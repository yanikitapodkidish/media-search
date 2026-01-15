from fastapi import HTTPException
import aiofiles
from aiofiles import os as aio_os
import uuid
from datetime import datetime
from app.core.models import Task
from app.core.models import TaskStatus
from app.core.models import db_helper  # Используем db_helper для сессий
from sqlalchemy.future import select
from sqlalchemy import delete
from app.core.search import search_with_range, add_file_to_milvus, delete_chunks_by_task_id
from app.core.exceptions import TaskRuntimeError


from typing import List
from pydantic import BaseModel

import websockets
import wave
import os
import json
import requests
import numpy as np
import logging

from app.core import settings

TZ = settings.api.tz
TRANSCRIPTIONS_DIR = settings.api.transcriptions_dir
VOSK_URL = settings.vosk.url
SILERO_URL = settings.silero.url


def now_moscow():
    """Функция для получения текущего времени в часовом поясе 'Europe/Moscow'."""
    return datetime.now(TZ).replace(tzinfo=None)

# Модель для результата поиска


class SearchResponse(BaseModel):
    chunk: str
    task_id: str


class TaskService:
    def __init__(self):
        # db_helper позволяет нам работать с сессиями
        self.db_helper = db_helper

    async def create(
        self, 
        name: str | None, 
        description: str | None,
        file_link: str | None = None
        ) -> Task:
        try:
            async for session in self.db_helper.session_dependency():
                task = Task(
                    task_id=str(uuid.uuid4()),
                    name=name if name is not None else None,
                    description=description if description is not None else None,
                    status=TaskStatus.CREATED,
                    transcribed=False,
                    file_link=file_link if file_link is not None else None
                )
                session.add(task)
                await session.commit()
                await session.refresh(task)
        except Exception as error:
            raise TaskRuntimeError(
                message='Не удалось создать задачу в базе данных'
            ) from error
        else:
            return task

    async def process_task(self, task_id: str, file_path: str) -> None:
        logging.info(f"Processing task {task_id}")
        async for session in self.db_helper.session_dependency():
            try:
                result = await session.execute(select(Task).where(Task.task_id == task_id))
                task = result.scalar_one_or_none()

                if not task:
                    return

                # Обновляем статус задачи на "processing"
                task.status = TaskStatus.PROCESSING
                task.updated_at = now_moscow()
                task.name = task.name if task.name else file_path.split(
                    '/', -1)
                session.add(task)
                await session.commit()

                # Мы можем попасть в эту функцию через перезапуск
                # Лучше не нагружать Воск лишний раз
                if not task.transcribed:
                    # Логика транскрипции
                    log_file_params(file_path)
                    # Если выпадет ошибка, дальше ничего не выполнится (так и
                    # надо)
                    transcription_link = await transcribe(task, file_path)
                    task.transcription_link = transcription_link
                    task.transcribed = True  # Меняем ссылку только если transcribe закончилась без ошибки
                    # Отражаем в статусе то, что задача выполнена частично
                    task.status = TaskStatus.TRANSCRIBED
                    task.updated_at = task.updated_at = now_moscow()
                    await session.commit()

                # Сохраняем транскрипцию в Milvus db
                # Это тоже может вывалиться с ошибкой
                add_file_to_milvus(task_id=task.task_id,
                                   text_path=task.transcription_link)
                task.status = TaskStatus.COMPLETED
                task.updated_at = task.updated_at = now_moscow()
                session.add(task)
                await session.commit()

            except Exception as e:
                logging.error(f"Ошибка: {e}", exc_info=True)
                await session.rollback()
                if task:
                    task.status = TaskStatus.FAILED
                    task.updated_at = now_moscow()
                    session.add(task)
                    await session.commit()
                print(f"Task {task_id} failed: {e}")
            finally:
                await session.close()
                if task:
                    if os.path.exists(file_path): 
                        logging.info(f"Removing file: {file_path}")
                        os.remove(file_path)
                    else:
                        logging.warning(f"{file_path} not found, skipping deletion")
                logging.info(f"Task {task_id} execution ended")

    async def get_by_task_id(self, task_id: str) -> Task | None:
        async for session in self.db_helper.session_dependency():
            result = await session.execute(select(Task).where(Task.task_id == task_id))
            return result.scalar_one_or_none()
        return None

    async def delete_by_task_id(self, task_id: str) -> Task | None:
        # Сначала удаляем чанки из Mivus, а затем уже из PSQL
        delete_chunks_by_task_id(task_id=task_id)

        # Удаляем запись о задаче из PSQL
        async for session in self.db_helper.session_dependency():
            # Находим задачу
            result = await session.execute(select(Task).where(Task.task_id == task_id))
            task = result.scalar_one_or_none()

            if task:
                # Удаляем файл транскрипции, если он существует
                if task.transcription_link and await aio_os.path.exists(task.transcription_link):
                    try:
                        await aio_os.remove(task.transcription_link)
                        logging.info(
                            f"Файл транскрипции {task.transcription_link} удалён.")
                    except Exception as e:
                        logging.error(
                            f"Ошибка при удалении файла транскрипции: {e}")
                        raise HTTPException(
                            status_code=500, detail="Ошибка при удалении файла транскрипции")

                # Удаляем из базы
                await session.execute(delete(Task).where(Task.task_id == task_id))
                await session.commit()  # Подтверждаем удаление

            return task  # Возвращаем удалённую задачу или None
        return None

    async def get_all(self) -> list[Task] | None:
        async for session in self.db_helper.session_dependency():
            result = await session.execute(select(Task).order_by(Task.updated_at.desc()))
            return result.scalars().all()
        return None

    async def get_all_in_range(
            self, page: int, amount: int) -> list[Task] | None:
        offset = (page - 1) * amount  # Рассчитать количество пропущенных строк
        async for session in self.db_helper.session_dependency():
            result = await session.execute(
                select(Task)
                .order_by(Task.updated_at.desc())
                .limit(amount)
                .offset(offset)  # Применить пагинацию
            )
            return result.scalars().all()
        return None

    async def search(self, search_str: str) -> List[SearchResponse]:
        # search_results = search(search_str, top_k=3)
        # top_k - сколько результатов хотим
        search_results = search_with_range(
            search_str, distance_threshold=0.5, top_k=10)
        # Возвращаем список из top_k статических объектов SearchResponse
        return [SearchResponse(chunk=f"{result.meta['start_time']}-\
                               {result.meta['end_time']}: \
                               {result.content}",
                               task_id=result.meta['task_id']) for result in search_results]


async def transcribe(task: Task, file_path: str):
    # Для записи в файл
    filename = file_path.split("/")[-1]
    base_name = os.path.splitext(filename)[0]  # Имя файла без расширения
    transcription_dir = os.path.join(TRANSCRIPTIONS_DIR, datetime.now(
        TZ).strftime('%Y-%m-%d'))  # Папка для хранения текстов
    os.makedirs(transcription_dir, exist_ok=True)  # Создаём папку, если её нет
    transcription_file_path = os.path.join(
        transcription_dir, f"{base_name}.txt")

    print(f"def transcribe: Task ID in transcribe func is {task.task_id}")
    vad_target_samples = 512

    async with websockets.connect(VOSK_URL) as websocket:
        audiofile = wave.open(file_path, "rb")
        original_rate = audiofile.getframerate()
        # Динамический буфер
        buffer_size = int(vad_target_samples * (original_rate // 512))

        await websocket.send('{ "config" : { "sample_rate" : %d } }' % (original_rate))

        # Создаём или очищаем файл перед записью
        async with aiofiles.open(transcription_file_path, mode="w") as f:
            pass

        while True:
            # Считываем массив байтов длиной `buffer_size` из аудиофайла
            data = audiofile.readframes(buffer_size)
            if len(data) == 0:
                break

            # Преобразование стерео в моно (если нужно)
            if audiofile.getnchannels() == 2:
                data = stereo_to_mono(data)

            await websocket.send(data)
            # С флагом decode=True всегда возвращает строку, а не байты
            result = await websocket.recv(decode=True)

            if '"result"' in result:
                transcription_result = process_result(result)  # type: ignore
                if transcription_result:
                    async with aiofiles.open(transcription_file_path, mode="a") as f:
                        await f.write(transcription_result + "\n")

        await websocket.send('{"eof" : 1}')
        # С флагом decode=True всегда возвращает строку, а не байты
        final_result = await websocket.recv(decode=True)
        transcription_result = process_result(final_result)  # type: ignore
        if transcription_result:
            async with aiofiles.open(transcription_file_path, mode="a") as f:
                await f.write(transcription_result)

        print("def transcribe: Transcription finished")

    # Вернуть путь к файлу
    return transcription_file_path


def process_result(data: str) -> str | None:
    """
    Эта функция необходима для обработки и записи результата транскрибации в БД.

    Принимает JSON-строку с промежуточным результатом и текстом из VOSK модели, затем обрабатывает и записывает в базу данных.

    Аргументы:
        data (str): Строка с данными в формате JSON.

    Ничего не возвращает.
    """
    # Преобразуем строку в словарь
    parsed_data = json.loads(data)
    if parsed_data["text"] == "":
        return None

    # Отправляем текст на пунктуацию, если в данных есть "text"
    text = parsed_data["text"]
    lang = 'ru'
    punctuated_text = punctuate(text, lang)
    if punctuated_text:
        parsed_data["text"] = punctuated_text

    # Получаем первое и последнее время
    start_time = min(parsed_data["result"], key=lambda x: x["start"])["start"]
    end_time = max(parsed_data["result"], key=lambda x: x["end"])["end"]

    # Преобразуем в формат hh:mm:ss
    formatted_start_time = seconds_to_time(start_time)
    formatted_end_time = seconds_to_time(end_time)
    # Удаляем ключ "result"
    del parsed_data["result"]

    return f"{formatted_start_time}-{formatted_end_time}: {parsed_data['text']}"


def seconds_to_time(seconds: float) -> str:
    """Преобразует секунды в формат mm:ss или hh:mm:ss в зависимости от времени"""
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours > 0:
        # Если есть часы, показываем полный формат hh:mm:ss
        return f"{int(hours):02}:{int(minutes):02}:{int(seconds):02}"
    else:
        # Если часов нет, показываем только mm:ss
        return f"{int(minutes):02}:{int(seconds):02}"


def punctuate(text: str, lang: str = 'ru') -> str | None:
    payload = {
        "text": text,
        "language": lang
    }
    try:
        response = requests.post(
            f"{SILERO_URL}/punctuation/punctuate", json=payload)
        response.raise_for_status()  # Вызывает ошибку, если ответ с кодом ошибки
        punctuated_text = response.json().get("punctuated_text")
        return punctuated_text
    except requests.RequestException as e:
        print(f"Ошибка при запросе к сервису пунктуации: {e}")
        return None


def stereo_to_mono(data: bytes):
    # Преобразование в массив numpy
    audio_data = np.frombuffer(data, dtype=np.int16)
    # Преобразование стерео в моно усреднением
    mono_data = (audio_data[0::2] + audio_data[1::2]) // 2
    return mono_data.astype(np.int16).tobytes()


def log_file_params(file_path: str) -> None:
    try:
        with wave.open(file_path, "rb") as wf:
            params = wf.getparams()
            n_channels, sampwidth, framerate, n_frames = params[:4]

            # Длительность аудио в секундах
            duration = n_frames / float(framerate)

            # Логирование параметров
            print(f"WAV File: {file_path}")
            print(f"Number of Channels: {n_channels}")
            print(f"Sample Width (bytes): {sampwidth}")
            print(f"Frame Rate (samples per second): {framerate}")
            print(f"Number of Frames: {n_frames}")
            print(f"Duration (seconds): {duration:.2f}")
    except wave.Error as e:
        print(f"Error processing WAV file: {e}")
