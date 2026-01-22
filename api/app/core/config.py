from pathlib import Path
from pydantic import BaseModel
from pydantic_settings import BaseSettings
from dotenv import find_dotenv, load_dotenv
import os

from zoneinfo import ZoneInfo

BASE_DIR = Path(__file__).parent.parent

load_dotenv(find_dotenv())


# Используем os.environ[], чтобы гарантировать, что переменные окружения заданы
TZ = os.environ["TZ"]
CONFIG = os.environ["CONFIG"]  # Рабочий каталог сервера
HOST_IP = os.environ["HOST_IP"]  # IP адрес сервера
HOST_NAME = os.environ["HOST_NAME"]  # DNS имя сервера
PORT_WEB = os.environ["PORT_WEB"]  # Порт WEB-клиента
PORT_API = os.environ["PORT_API"]  # Порт endpoints
UPLOADS_DIR = os.environ["UPLOADS_DIR"]  # Папка загрузки медиафайлов
TRANSCRIPTIONS_DIR = os.environ["TRANSCRIPTIONS_DIR"] # Папка для выгрузки протоколов
EXPECTED_FORMATS = {
    "mp4", "mov", "avi", "mkv", "flv", "wmv", "webm", "3gp", "mpg", "mpeg",  # Видео
    "wav", "mp3", "ogg", "oga", "opus", "flac", "m4a", "aac", "wma", "amr",  # Аудио
}

VOSK_URL = os.environ["VOSK_URL"]  # URL Vosk модели

SILERO_URL = os.environ["SILERO_URL"]  # URL Silero API сервера

MILVUS_URL = os.environ["MILVUS_URL"]  # URL Milvus
MILVUS_COLLECTION = os.environ["MILVUS_COLLECTION"]  # Рабочая коллекция Milvus

EMB_URL = os.environ["EMB_URL"]  # URL Infinity
EMB_MODEL = os.environ["EMB_MODEL"]  # Модель embeddings

POSTGRES_USER = os.environ["POSTGRES_USER"]  # Пользователь PostgreeSQL
POSTGRES_PASSWORD = os.environ["POSTGRES_PASSWORD"]  # Пароль PostgreeSQL
POSTGRES_DB = os.environ["POSTGRES_DB"]  # БД PostgreeSQL


class AuthJWT(BaseModel):
    private_key_path: Path = BASE_DIR / "certs" / "jwt-private.pem"
    public_key_path: Path = BASE_DIR / "certs" / "jwt-public.pem"
    algorithm: str = "RS256"
    access_token_expire_minutes: int = 600


class ApiSettings(BaseModel):
    tz: ZoneInfo = ZoneInfo(TZ)
    config: str = CONFIG
    host_ip: str = HOST_IP
    host_name: str = HOST_NAME
    port_web: str = PORT_WEB
    port_api: str = PORT_API
    uploads_dir: str = UPLOADS_DIR
    transcriptions_dir: str = TRANSCRIPTIONS_DIR
    expected_formats: set[str] = EXPECTED_FORMATS


class VoskSettings(BaseModel):
    url: str = VOSK_URL


class SileroSettings(BaseModel):
    url: str = SILERO_URL


class DbSettings(BaseModel):
    user: str = POSTGRES_USER
    pswd: str = POSTGRES_PASSWORD
    db: str = POSTGRES_DB
    url: str = f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@msearch-db:5432/{POSTGRES_DB}"
    echo: bool = False


class EmbSettings(BaseModel):
    url: str = EMB_URL
    model: str = EMB_MODEL


class MilvusSettings(BaseModel):
    url: str = MILVUS_URL
    collection: str = MILVUS_COLLECTION


class Settings(BaseSettings):
    api_v1_prefix: str = "/api/v1"
    auth_jwt: AuthJWT = AuthJWT()
    api: ApiSettings = ApiSettings()
    vosk: VoskSettings = VoskSettings()
    silero: SileroSettings = SileroSettings()
    db: DbSettings = DbSettings()
    emb: EmbSettings = EmbSettings()
    milvus: MilvusSettings = MilvusSettings()
    # db_echo: bool = True


settings = Settings()
