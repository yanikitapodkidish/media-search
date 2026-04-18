from haystack import Document  # type: ignore
from pymilvus import connections, Collection  # type: ignore
import re
from milvus_haystack import MilvusDocumentStore  # type: ignore
from haystack.components.embedders import OpenAITextEmbedder  # type: ignore
import os
import logging
from typing import List
from app.core import settings
import httpx


EMBEDDING_MODEL = settings.emb.model
EMBEDDING_URL = settings.emb.url
MILVUS_URL = settings.milvus.url
COLLECTION_NAME = settings.milvus.collection


class CustomEmbeddings:
    def __init__(self, model: str = EMBEDDING_MODEL,
                 api_url: str = EMBEDDING_URL + '/embeddings'):
        self.model = model
        self.api_url = api_url

    def __str__(self):
        return f"CustomEmbeddings(model={self.model}, api_url={self.api_url})"

    def embed_query(self, text: str):
        # Формируем запрос
        payload = {
            "input": [text],
            "model": self.model,
            "user": "string"
        }

        # Отправляем POST-запрос
        response = httpx.post(
            url=self.api_url,
            json=payload
        )

        # Проверяем успешность запроса
        logging.info(response.raise_for_status())

        embedding = response.json()["data"][0]["embedding"]
        return embedding


def connect_to_milvus():
    try:
        if MILVUS_URL.startswith("http://"):
            host = MILVUS_URL.split("://")[1].split(":")[0]
            port = int(MILVUS_URL.split(":")[-1])
            connections.connect("default", host=host, port=port)
        else:
            connections.connect("default", uri=f"{MILVUS_URL}") 
        logging.info("Connected to Milvus successfully.")
    except Exception as e:
        logging.error(f"Failed to connect to Milvus: {e}")
        raise


def create_document_store(
        collection_name: str = COLLECTION_NAME) -> MilvusDocumentStore:
    store = MilvusDocumentStore(
        connection_args={"uri": MILVUS_URL},
        collection_name=collection_name,
        index_params={
            "metric_type": "L2",
            "index_type": "HNSW",
            "params": {"M": 8, "efConstruction": 64},
        }
    )
    logging.info('Milvus connected.')
    return store


def search_with_range(
    question: str,
    distance_threshold: float = 0.3,
    range_filter: float = 0,
    top_k: int = 10,
    collection_name: str = COLLECTION_NAME
) -> List[Document]:

    connect_to_milvus()

    # Загрузка коллекции
    collection = Collection(name=collection_name)
    collection.load()
    logging.info(f"Collection {collection.name} {collection.schema=}")

    # Генерация эмбеддинга для запроса
    if not os.environ.get("OPENAI_API_KEY"):
        os.environ["OPENAI_API_KEY"] = "123"  # Костыль для OpenAITextEmbedder

    embedder = OpenAITextEmbedder(
        model=EMBEDDING_MODEL, api_base_url=EMBEDDING_URL)
    embedding_result = embedder.run(question)
    query_embedding = embedding_result["embedding"]  # Извлекаем эмбеддинг

    # Параметры поиска
    search_params = {
        "metric_type": "L2",  # radius < distance <= range_filter
        "params": {
            "radius": distance_threshold,  # Максимальное расстояние
            # Минимальное расстояние (опционально)
            "range_filter": range_filter
        }
    }

    # Выполнение поиска
    results = collection.search(
        data=[query_embedding],
        anns_field="vector",
        param=search_params,
        limit=top_k,  # Максимальное количество результатов
        output_fields=["start_time", "end_time", "task_id", "text"]
    )
    logging.info(f"{results=}")

    # Преобразование результатов в формат Haystack Document
    documents = []
    for hits in results:
        logging.info(f"{hits=}")
        for hit in hits:
            logging.info(f"{hit=}")
            documents.append(
                Document(
                    # Предположим, что текст хранится в поле "text"
                    content=hit.entity.get("text"),
                    meta={
                        "distance": hit.distance,
                        "start_time": hit.entity.get("start_time"),
                        "end_time": hit.entity.get("end_time"),
                        "task_id": hit.entity.get("task_id")
                    }
                )
            )

    logging.info(f"{documents=}")
    return documents


def delete_chunks_by_task_id(
        task_id: str, collection_name: str = COLLECTION_NAME):
    """
    Удаляет все документы из Milvus, у которых task_id совпадает с переданным.

    Параметры:
    - task_id (str): ID задачи, для которой нужно удалить связанные документы.
    - collection_name (str, optional): Имя коллекции в Milvus, где выполняется удаление.
    """
    connect_to_milvus()

    # Загрузка коллекции
    collection = Collection(name=collection_name)
    collection.load()

    # query или search методы не нужны, используем delete с выражением
    collection.delete(f'task_id like "{task_id}"')


def init_embeddings() -> CustomEmbeddings:
    """Инициализация модели для получения векторов-представлений текста."""
    embeddings = CustomEmbeddings()
    logging.info(f'Embedding model connected. {embeddings=}')
    return embeddings


def get_embeddings(model, text):
    """Получение векторного представления text с помощью model."""
    return model.embed_query(text)


def parse_line(line: str) -> tuple[str | None, str | None, str | None]:
    """Парсит строку и возвращает start_time, end_time и текст."""
    match = re.match(
        r"(\d{1,2}:\d{2}(?::\d{2})?)-(\d{1,2}:\d{2}(?::\d{2})?): (.+)", line)
    if match:
        return match.group(1), match.group(2), match.group(3)
    return None, None, None


class MilvusDocumentWriter():
    def __init__(
        self,
        task_id: str,
        text_path: str,
        collection_name: str = COLLECTION_NAME,
        max_lines: int = 1,
        overlap: int = 1,
        max_chars: int = 100
    ):
        self.emb_model = init_embeddings()
        self.document_store = create_document_store(
            collection_name=collection_name)

        self.task_id = task_id
        self.text_path = text_path
        self.max_lines = max_lines
        self.overlap = overlap
        self.max_chars = max_chars

    def __append_documents(self, buffer):
        content = " ".join(buffer)
        self.documents.append(Document(
            content=content,
            meta={"start_time": self.start_time,
                  "end_time": self.end_time,
                  "task_id": self.task_id
                  },
            embedding=get_embeddings(self.emb_model, content),
        ))

    def __fill_documents(self):
        buffer = []
        self.start_time, self.end_time = None, None
        with open(self.text_path, encoding='utf-8') as f:
            logging.info(f'File {self.text_path} was opened.')
            for line in f:
                line = line.strip()
                if not line:
                    continue

                cur_start_time, cur_end_time, text = parse_line(line)
                if not text:
                    continue

                if self.start_time is None:
                    self.start_time = cur_start_time
                self.end_time = cur_end_time

                buffer.append(text)

                if (len(buffer) >= self.max_lines
                        and len(" ".join(buffer)) >= self.max_chars):
                    self.__append_documents(buffer)

                    # Сдвиг назад на overlap строк
                    buffer = buffer[-self.overlap:] if self.overlap > 0 else []
                    self.start_time = cur_start_time if self.overlap > 0 else None

            # Добавляем оставшиеся строки, если они есть
            if buffer and len(buffer) != 1:
                self.__append_documents(buffer)

    def process_file(self):
        self.documents = []
        self.__fill_documents()
        if self.documents:
            self.document_store.write_documents(self.documents)
            logging.info(
                f'File is written in Milvus. Total documents in store: {self.document_store.count_documents()}')
        else:
            logging.info('There is nothing to writte in Milvus')


def add_file_to_milvus(
    task_id: str,
    text_path: str,
    collection_name: str = COLLECTION_NAME,
    max_lines: int = 1,
    overlap: int = 0,
    max_chars: int = 100
) -> None:
    """
    Загружает текстовые данные из указанного файла и сохраняет их в коллекцию Milvus с векторными представлениями.

    Параметры:
    - task_id (str): ID задачи в БД Postgres, по которому можно найти всю информацию о протоколе.
    - text_path (str): Путь к текстовому файлу, содержащему данные в формате "start_time, end_time, текст".
    - audio_path (str, optional): Путь к связанному аудиофайлу. По умолчанию - пустая строка.
    - collection_name (str, optional): Имя коллекции в Milvus для хранения данных. По умолчанию - значение COLLECTION_NAME.
    - max_lines (int, optional): Максимальное количество строк текста, объединяемых в один документ. По умолчанию - 5.
    - overlap (int, optional): Количество строк перекрытия между соседними документами. По умолчанию - 1.

    Возвращаемое значение:
    - None
    """
    logging.info('Start adding file to Milvus.')

    writer = MilvusDocumentWriter(
        task_id=task_id,
        text_path=text_path,
        collection_name=collection_name,
        max_lines=max_lines,
        overlap=overlap,
        max_chars=max_chars
    )
    writer.process_file()

    logging.info('Ended adding file to Milvus')
