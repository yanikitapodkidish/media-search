from typing import Any, Optional

class MediaServiceError(Exception):
    """Базовый класс для всех ошибок бизнес-логики сервиса."""
    def __init__(self, message: str, detail: Optional[Any] = None):
        super().__init__(message)
        self.message = message
        self.detail = detail

class InvalidFileFormat(MediaServiceError):
    """Вызывается, когда формат файла не поддерживается или поврежден."""
    pass

class TaskRuntimeError(MediaServiceError):
    """Вызывается при ошибках во время выполнения задачи (например, сбой ffmpeg)."""
    pass
