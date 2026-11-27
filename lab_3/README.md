# Лабораторная работа №3: Валидация и обработка ошибок в API

## Цель работы

Добавить валидацию входных данных, реализовать бизнес-правила, настроить обработку ошибок с понятными сообщениями и логирование.

## Стек технологий

- Язык программирования: Python 3.12
- Фреймворк: FastAPI + Uvicorn
- Валидация данных: Pydantic v2 (Field, EmailStr, field_validator)
- Контейнеризация: Docker, Docker Compose
- Логирование: встроенный модуль logging

## Что добавлено по сравнению с lab_2

| Фича | Описание |
|------|----------|
| Field(min_length, max_length) | Валидация длины имени (2-50 символов) |
| Field(ge=1, le=150) | Валидация возраста (1-150) |
| EmailStr | Проверка формата email |
| pattern | Роль только admin, user или moderator |
| field_validator | Запрет цифр в имени, авто-Capitalize |
| Бизнес-правило | Admin должен быть старше 18 лет |
| Бизнес-правило | Уникальный email (ошибка 409) |
| Бизнес-правило | Нельзя удалить последнего админа (ошибка 403) |
| exception_handler | Структурированный JSON при любых ошибках |
| logging | Логирование всех запросов и ошибок в консоль |

## Структура проекта

- app/main.py — код API с валидацией, бизнес-правилами и обработкой ошибок.
- requirements.txt — зависимости (fastapi, uvicorn, pydantic[email]).
- Dockerfile — без изменений от lab_2.
- docker-compose.yml — без изменений от lab_2.

## Эндпоинты API

| Метод  | Путь             | Описание                          | Статус-коды              |
|--------|------------------|-----------------------------------|--------------------------|
| GET    | /users           | Получить всех пользователей       | 200                      |
| GET    | /users/{id}      | Получить пользователя по ID       | 200, 400, 404            |
| POST   | /users           | Создать нового пользователя       | 201, 409, 422            |
| PUT    | /users/{id}      | Полностью обновить пользователя   | 200, 400, 404, 409, 422  |
| PATCH  | /users/{id}      | Частично обновить пользователя    | 200, 400, 404, 409, 422  |
| DELETE | /users/{id}      | Удалить пользователя              | 204, 400, 403, 404       |

## Модель данных User

| Поле  | Тип      | Обязательное | Валидация                              |
|-------|----------|--------------|----------------------------------------|
| id    | int      | авто         | Уникальный идентификатор               |
| name  | string   | да           | 2-50 символов, без цифр, авто-Capitalize |
| email | string   | да           | Валидный email формат, уникальный      |
| age   | int      | да           | От 1 до 150                            |
| role  | string   | нет          | Только admin, user или moderator       |

## Структура ошибки

Все ошибки возвращаются в едином формате:

{
  "error": "HTTP_ERROR",
  "detail": "Описание ошибки",
  "status_code": 422,
  "timestamp": 1700000000.0
}

## Инструкция по запуску

1. Перейти в директорию проекта:

cd lab_3

2. Собрать образ и запустить контейнер:

docker compose up --build

3. Открыть документацию API в браузере:

Swagger UI: http://localhost:8000/docs

## Примеры проверки валидации

Короткое имя (ошибка 422):

curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d "{\"name\":\"A\",\"email\":\"test@test.com\",\"age\":20}"

Неверный email (ошибка 422):

curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d "{\"name\":\"Aren\",\"email\":\"not-an-email\",\"age\":20}"

Возраст вне диапазона (ошибка 422):

curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d "{\"name\":\"Aren\",\"email\":\"test@test.com\",\"age\":200}"

Цифры в имени (ошибка 422):

curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d "{\"name\":\"Aren123\",\"email\":\"test@test.com\",\"age\":20}"

Успешное создание:

curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d "{\"name\":\"aren\",\"email\":\"aren@test.com\",\"age\":20,\"role\":\"admin\"}"

Admin младше 18 (ошибка 422):

curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d "{\"name\":\"Kid\",\"email\":\"kid@test.com\",\"age\":15,\"role\":\"admin\"}"

Дубликат email (ошибка 409):

curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d "{\"name\":\"Aren Two\",\"email\":\"aren@test.com\",\"age\":25}"

Удаление последнего админа (ошибка 403):

curl -X DELETE http://localhost:8000/users/1

Пользователь не найден (ошибка 404):

curl http://localhost:8000/users/999

## Результаты работы

### Скриншот 1 — Логи сервера в терминале Docker

![Логи сервера](screenshots/logs.png)

### Скриншот 2 — Примеры ответов API (валидация, бизнес-правила, ошибки)

![Примеры ответов](screenshots/responses.png)

- Все входные данные валидируются (формат, тип, диапазон).
- Бизнес-правила enforced (уникальный email, возраст админа, последний админ).
- Все ошибки возвращаются в структурированном JSON формате.
- Все запросы и ошибки логируются в консоль Docker-контейнера.
- Обработаны сценарии: обычные, граничные, ошибочные.

## Остановка контейнера

docker compose down