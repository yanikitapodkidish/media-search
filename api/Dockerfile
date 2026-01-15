FROM python:3.10-slim-bookworm

ARG MSEARCH_ENV

# Устанавливаем переменные окружения
ENV MSEARCH_ENV=${MSEARCH_ENV} \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100

# Устанавливаем системные зависимости
RUN apt-get -y update && \
    apt-get install -y \
    curl \
    ffmpeg

WORKDIR /app

# Копируем requirements.txt и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем остальной проект из ./voice-to-text/backend/
COPY . .

ARG PORT_API
ARG HOST

ENV PORT_API=${PORT_API}
ENV HOST=${HOST}

# Открываем порт для сервера
EXPOSE ${PORT_API}

# Запускаем приложение
CMD ["sh", "-c", "uvicorn app.server:app --host=${HOST} --port=${PORT_API}"]