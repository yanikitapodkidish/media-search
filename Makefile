# --- Параметры Infinity (embedding модель для семантического поиска) ---
EMB_MODEL := intfloat-multilingual-e5-base
EMB_MODEL_DIR := ~/models/$(EMB_MODEL)
EMB_PORT := 7997
EMB_CONTAINER_NAME := infinity-embedding
HF_CACHE_DIR := $(EMB_MODEL_DIR)

# Скачивание embedding модели
download_emb_model:
	mkdir -p $(EMB_MODEL_DIR)
	sudo apt update
	sudo apt install -y git-lfs
	git clone https://huggingface.co/$(EMB_MODEL) $(EMB_MODEL_DIR)
	cd $(EMB_MODEL_DIR) && git lfs install && git lfs pull

# Запуск Infinity через официальный Docker-контейнер с уже скачанной моделью
start_infinity:
	docker run -d --rm --name $(EMB_CONTAINER_NAME) \
	-v $(EMB_MODEL_DIR):/models/$(EMB_MODEL) \
	-p $(EMB_PORT):$(EMB_PORT) \
	michaelf34/infinity:latest v2 \
	--model-id /models/$(EMB_MODEL) \
	--port $(EMB_PORT)

# Остановка контейнера Infinity
stop_infinity:
	docker stop $(EMB_CONTAINER_NAME)


# --- Параметры Vosk (спич-ту-текст) ---
VOSK_MODEL := vosk-model-small-ru-0.22
VOSK_MODEL_DIR := ~/models/$(VOSK_MODEL)
VOSK_PORT := 2700
VOSK_CONTAINER_NAME := vosk-small

# Скачивание модели Vosk
download_vosk_model:
	mkdir -p ~/models
	wget -O ~/models/$(VOSK_MODEL).zip https://alphacephei.com/vosk/models/$(VOSK_MODEL).zip
	unzip -o ~/models/$(VOSK_MODEL).zip -d ~/models
	rm ~/models/$(VOSK_MODEL).zip

# Запуск Vosk в Docker с локальной моделью
start_vosk:
	docker run -d --rm --name $(VOSK_CONTAINER_NAME) \
	-p $(VOSK_PORT):2700 \
	-v $(VOSK_MODEL_DIR):/opt/vosk-model-ru/model \
	alphacep/kaldi-ru:latest

# Остановка контейнера Vosk
stop_vosk:
	docker stop $(VOSK_CONTAINER_NAME)


# --- Команды для запуска/остановки всех сервисов ---
start_all: start_infinity start_vosk

stop_all: stop_infinity stop_vosk
