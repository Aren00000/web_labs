# Лабораторная работа №2: REST API для CRUD операций

## Цель работы

Спроектировать и реализовать REST API для сущности User с полным набором CRUD операций, корректными HTTP статус-кодами и автоматической OpenAPI документацией.

## Стек технологий

- Язык программирования: Python 3.12
- Фреймворк: FastAPI + Uvicorn
- Валидация данных: Pydantic
- Контейнеризация: Docker, Docker Compose
- Документация API: Swagger UI, ReDoc (встроены в FastAPI)

## Структура проекта

- app/main.py — код REST API с эндпоинтами CRUD для сущности User.
- requirements.txt — зависимости проекта (fastapi, uvicorn).
- Dockerfile — конфигурация сборки Docker-образа на базе python:3.12-slim.
- docker-compose.yml — описание сервиса для запуска контейнера с пробросом порта 8000:8000.

## Эндпоинты API

| Метод  | Путь             | Описание                          | Статус-код успеха |
|--------|------------------|-----------------------------------|-------------------|
| GET    | /users           | Получить всех пользователей       | 200               |
| GET    | /users/{id}      | Получить пользователя по ID       | 200               |
| POST   | /users           | Создать нового пользователя       | 201               |
| PUT    | /users/{id}      | Полностью обновить пользователя   | 200               |
| PATCH  | /users/{id}      | Частично обновить пользователя    | 200               |
| DELETE | /users/{id}      | Удалить пользователя              | 204               |

## Модель данных User

| Поле  | Тип      | Обязательное | Описание            |
|-------|----------|--------------|---------------------|
| id    | int      | авто         | Уникальный идентификатор |
| name  | string   | да           | Имя пользователя    |
| email | string   | да           | Email пользователя  |
| age   | int      | нет          | Возраст             |

## Инструкция по запуску

1. Перейти в директорию проекта:

cd lab_2

2. Собрать образ и запустить контейнер:

docker compose up --build

3. Открыть документацию API в браузере:

Swagger UI: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc

## Примеры запросов

Создать пользователя:

curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d "{\"name\":\"Aren\",\"email\":\"aren@test.com\",\"age\":20}"

Получить всех пользователей:

curl http://localhost:8000/users

Получить пользователя по ID:

curl http://localhost:8000/users/1

Обновить пользователя полностью:

curl -X PUT http://localhost:8000/users/1 -H "Content-Type: application/json" -d "{\"name\":\"Aren Updated\",\"email\":\"new@test.com\",\"age\":21}"

Частично обновить пользователя:

curl -X PATCH http://localhost:8000/users/1 -H "Content-Type: application/json" -d "{\"age\":22}"

Удалить пользователя:

curl -X DELETE http://localhost:8000/users/1

## Результаты работы

- Реализован полноценный CRUD API для сущности User.
- Все эндпоинты возвращают корректные HTTP статус-коды (200, 201, 204, 404, 422).
- Валидация входящих данных через Pydantic модели.
- Автоматическая генерация OpenAPI спецификации (Swagger UI и ReDoc).
- Приложение упаковано в Docker-контейнер и запускается через docker-compose.

## Остановка контейнера

docker compose down