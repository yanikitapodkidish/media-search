FROM python:3.10-slim-bookworm

ARG MSEARCH_ENV
ENV MSEARCH_ENV=${MSEARCH_ENV} \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100

RUN apt-get -y update && \
    apt-get install -y \
    curl \
    ffmpeg

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

COPY ./entrypoint.sh .
RUN chmod +x entrypoint.sh

ARG PORT_API
ARG HOST
ENV PORT_API=${PORT_API}
ENV HOST=${HOST}
EXPOSE ${PORT_API}

# CMD ["sh", "-c", "uvicorn app.server:app --host=${HOST} --port=${PORT_API}"]
CMD ["./entrypoint.sh"]