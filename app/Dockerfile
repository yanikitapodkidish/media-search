# syntax=docker/dockerfile:1

ARG NODE_VERSION=20.11.1

FROM node:${NODE_VERSION}-alpine

# Установим переменную окружения по умолчанию как development
ENV NODE_ENV=development

WORKDIR /usr/src/app

# # Копируем файл .env в контейнер
# COPY .env .env

# Копируем package.json и package-lock.json перед установкой зависимостей
# COPY package.json package-lock.json ./
COPY package.json ./

# Установим все зависимости, включая devDependencies
RUN npm config set registry https://registry.npmjs.org/ && \
    npm install --verbose && \
    chmod -R a+x node_modules

# Копируем весь проект в контейнер
COPY . .

ARG VUE_APP_SERVER_PORT
ARG VUE_APP_SERVER_IP

ENV VUE_APP_SERVER_PORT=${VUE_APP_SERVER_PORT}
ENV VUE_APP_SERVER_IP=${VUE_APP_SERVER_IP}

# Экспонируем порт
EXPOSE ${VUE_APP_SERVER_PORT}

# Запускаем сервер разработки
CMD ["sh", "-c", "npm run serve -- --port=${VUE_APP_SERVER_PORT}"]

