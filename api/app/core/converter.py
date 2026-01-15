import logging
import traceback
from app.core import settings
from app.core.exceptions import InvalidFileFormat, TaskRuntimeError
import soundfile as sf  # type: ignore
import os
import subprocess
import json

TZ = settings.api.tz
UPLOADS_DIR = settings.api.uploads_dir
EXPECTED_FORMATS = settings.api.expected_formats


class Converter:
    @staticmethod
    def convert_file(file_path: str) -> str | None:
        """Принимает на вход путь к файлу с расширениями:
        wav, mp3, mp4, mov, avi, mkv, flv, wmv, webm, 3gp. \n
        Если расширение другое, выбрасывет ошибку InvalidFileFormat \n
        Если происходит ошибка конвертации, выбрасывает TaskRuntimeError"""
        extension = file_path.rsplit(".", 1)[1].lower()
        logging.debug(f'Converter: Got file \n {file_path=} \n {extension=} \n')
        if extension not in EXPECTED_FORMATS:
            raise InvalidFileFormat(
                f'Обработка формата {extension} не поддерживается на сервере.'
            )
        try:
            new_filepath = f'{file_path.rsplit(".", 1)[0]}.wav'
            if extension == "mp3":
                mp3_to_wav(file_path, new_filepath, 25 * 1024 * 8)
            if extension in {'mp4', 'mov', 'avi', 'mkv',
                             'flv', 'wmv', 'webm', '3gp'}:
                extract_audio(input_file=file_path, output_file=new_filepath)
            logging.info(f"Converter: convert_file method returns {new_filepath=} to task manager")
        except Exception as error:
            logging.error(f"Error while extracting audio: {error}")
            os.remove(file_path)
            raise TaskRuntimeError("Ошибка при конвертации файла.") from error
        else:
            if file_path!=new_filepath: os.remove(file_path)
            return new_filepath


def get_sample_rate(input_file: str) -> int:
    """Команда ffprobe для получения информации о частоте дискретизации"""
    command = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "a:0",
        "-show_entries", "stream=sample_rate",
        "-of", "json",
        input_file
    ]
    # Запуск команды и получение информации о частоте дискретизации
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe error: {result.stderr}")

    info = json.loads(result.stdout)
    # Извлечение частоты дискретизации
    sample_rate = int(info['streams'][0]['sample_rate'])
    return sample_rate


def extract_audio(input_file: str, output_file: str):
    """Функция для отделения аудиодорожки от видеофайлов"""
    sample_rate = get_sample_rate(input_file)
    command = [
        "ffmpeg",
        "-i", input_file,         # Входной файл (видео)
        "-vn",                     # Отключение видео
        "-acodec", "pcm_s16le",    # Кодек для WAV
        "-ar", str(sample_rate),   # Частота дискретизации
        "-ac", "1",                # Один аудиоканал
        "-f", "wav",               # Явно указываем формат WAV
        output_file                # Выходной файл (wav)
    ]

    result = subprocess.run(command, check=True,
                            capture_output=True, text=True)
    if result.returncode != 0:
        logging.error(f"ffmpeg error: {result.stderr}")
        raise RuntimeError(f"ffmpeg error: {result.stderr}")

    logging.info(
        f"Audio extraction complete. Output file saved as {output_file}")


def mp3_to_wav(file_path: str, new_filepath: str, buffer: int) -> str | None:
    try:
        input_file = sf.SoundFile(file_path, "r")
        output_file = sf.SoundFile(
            new_filepath,
            "w",
            samplerate=input_file.samplerate,
            channels=input_file.channels,
        )

        while input_file.tell() < input_file.frames:
            pos = input_file.tell()
            if pos + buffer < input_file.frames:
                data = input_file.read(buffer)
                output_file.write(data)
            else:
                data = input_file.read(input_file.frames - pos)
                output_file.write(data)
                break

            pos += buffer
            input_file.seek(pos)
            output_file.seek(pos)

        input_file.close()
        output_file.close()
        return new_filepath
    except Exception:
        logging.error("Something went wrong while converting mp3 file")
        logging.error(traceback.format_exc())
        return None
