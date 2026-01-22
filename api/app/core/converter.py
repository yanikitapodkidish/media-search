import logging
import os
import subprocess
import json
from app.core import settings
from app.core.exceptions import InvalidFileFormat, TaskRuntimeError

TZ = settings.api.tz
UPLOADS_DIR = settings.api.uploads_dir
EXPECTED_FORMATS = settings.api.expected_formats


class Converter:
    @staticmethod
    def convert_file(file_path: str) -> str | None:
        """
        Принимает на вход путь к медиафайлу (видео или аудио).
        Конвертирует его в WAV (16kHz, mono, pcm_s16le) с помощью ffmpeg.
        
        Если расширение не поддерживается -> InvalidFileFormat
        Если ошибка конвертации -> TaskRuntimeError
        """
        extension = file_path.rsplit(".", 1)[1].lower()
        logging.debug(f'Converter: Got file {file_path} ({extension})')
        if extension not in EXPECTED_FORMATS:
            raise InvalidFileFormat(
                f'Обработка формата {extension} не поддерживается на сервере.'
            )
        new_filepath = f'{file_path.rsplit(".", 1)[0]}.wav'        
        try:
            convert_to_wav(input_file=file_path, output_file=new_filepath)
            logging.info(f"Converter: Success. New file: {new_filepath}")
        except Exception as error:
            logging.error(f"Error while converting file: {error}")
            if os.path.exists(file_path):
                os.remove(file_path)
            if os.path.exists(new_filepath) and new_filepath != file_path:
                 os.remove(new_filepath)
            raise TaskRuntimeError("Ошибка при конвертации файла.") from error
        else:
            if file_path != new_filepath and os.path.exists(file_path):
                os.remove(file_path)
            return new_filepath


def convert_to_wav(input_file: str, output_file: str):
    """
    Универсальная функция конвертации любого поддерживаемого ffmpeg формата в WAV.
    Параметры жестко заданы под требования Vosk/Whisper:
    - ar (Sample Rate): берем из исходника (или можно форсировать 16000)
    - ac 1 (Mono)
    - pcm_s16le (Codec)
    """
    command = [
        "ffmpeg",
        "-y",                      # Перезаписать output если существует
        "-i", input_file,          # Вход
        "-vn",                     # Без видео
        "-acodec", "pcm_s16le",    # Кодек WAV
        "-ar", "16000",        # Частота
        "-ac", "1",                # Моно
        "-f", "wav",               # Формат контейнера
        "-threads", "1",           # Ограничиваем потоки ffmpeg, чтобы не забить CPU (опционально)
        "-loglevel", "error",      # Меньше мусора в логах
        output_file
    ]
    result = subprocess.run(command, capture_output=True, text=True)    
    if result.returncode != 0:
        logging.error(f"ffmpeg conversion error: {result.stderr}")
        raise RuntimeError(f"ffmpeg error: {result.stderr}")
    logging.info(f"Conversion complete: {output_file}")
