# Лабораторная работа №4: Архитектура приложения с разделением слоёв

## Цель работы

Провести рефакторинг API: разделить код на слои Handler/Service/Repository, внедрить Dependency Injection, вынести конфигурацию в переменные окружения и подключить базу данных через ORM SQLAlchemy.

## Стек технологий

- Язык программирования: Python 3.12
- Фреймворк: FastAPI + Uvicorn
- ORM: SQLAlchemy 2.0 (async)
- База данных: SQLite (aiosqlite)
- Валидация: Pydantic v2 + pydantic-settings
- Контейнеризация: Docker, Docker Compose

## Архитектура приложения

Запрос проходит через 3 слоя:

Handler → Service → Repository → Database

| Слой | Файл | Ответственность |
|------|------|-----------------|
| Handler | handlers/user_handler.py | Роутинг, привязка URL к функциям, сериализация ответа |
| Service | services/user_service.py | Бизнес-правила, валидация логики, логирование |
| Repository | repositories/user_repository.py | SQL запросы к БД через SQLAlchemy |
| Models | models.py | ORM модель таблицы users |
| Schemas | schemas.py | Pydantic модели для валидации входа и выхода |
| Dependencies | dependencies.py | Dependency Injection (DI) |
| Config | config.py | Переменные окружения через pydantic-settings |
| Database | database.py | Подключение к БД, сессии, инициализация таблиц |

## Структура проекта

- app/main.py — точка входа, регистрация роутеров, обработчики ошибок, lifespan.
- app/config.py — настройки приложения из переменных окружения (APP_DEBUG, APP_DB_URL).
- app/database.py — async engine, sessionmaker, функция get_db() для DI.
- app/models.py — ORM модель UserModel (таблица users).
- app/schemas.py — Pydantic схемы UserCreate, UserUpdate, UserResponse.
- app/dependencies.py — фабрики зависимостей get_user_repo(), get_user_service().
- app/handlers/user_handler.py — APIRouter с эндпоинтами CRUD.
- app/services/user_service.py — бизнес-логика (уникальность email, возраст админа, последний админ).
- app/repositories/user_repository.py — методы работы с БД (get_all, get_by_id, create, update, delete).
- requirements.txt — зависимости.
- Dockerfile — сборка образа.
- docker-compose.yml — запуск с volume для сохранения БД.

## Эндпоинты API

| Метод  | Путь             | Описание                          | Статус-коды              |
|--------|------------------|-----------------------------------|--------------------------|
| GET    | /users           | Получить всех пользователей       | 200                      |
| GET    | /users/{id}      | Получить пользователя по ID       | 200, 400, 404            |
| POST   | /users           | Создать нового пользователя       | 201, 409, 422            |
| PUT    | /users/{id}      | Полностью обновить пользователя   | 200, 400, 404, 409, 422  |
| PATCH  | /users/{id}      | Частично обновить пользователя    | 200, 400, 404, 409, 422  |
| DELETE | /users/{id}      | Удалить пользователя              | 204, 400, 403, 404       |

## Конфигурация через переменные окружения

Все настройки вынесены в app/config.py и читаются из env:

| Переменная     | По умолчанию                        | Описание                    |
|----------------|-------------------------------------|-----------------------------|
| APP_APP_NAME   | Lab 4 API                           | Название приложения         |
| APP_DEBUG      | false                               | Режим отладки (SQL echo)    |
| APP_DB_URL     | sqlite+aiosqlite:///./users.db      | Строка подключения к БД     |

В docker-compose.yml переопределено:
- APP_DEBUG=true
- APP_DB_URL=sqlite+aiosqlite:///./data/users.db

## Dependency Injection

FastAPI автоматически внедряет зависимости через Depends():

get_user_service() → зависит от get_user_repo() → зависит от get_db()

Каждый запрос получает свежую сессию БД, которая закрывается автоматически после завершения запроса.

## Инструкция по запуску

1. Перейти в директорию проекта:

cd lab_4

2. Собрать образ и запустить контейнер:

docker compose up --build

3. Открыть документацию API:

http://localhost:8000/docs

4. Проверить работу через curl или Swagger UI.

## Результаты работы

### Скриншот 1 — Swagger UI (все эндпоинты работают)

![Swagger UI](screenshots/architecture.png)

### Скриншот 2 — Логи сервера (Service layer + ошибки)

![Логи](screenshots/logs.png)

### Скриншот 3 — Пример ответа API

![Ответ API](screenshots/response.png)

- Код разделён на 3 слоя: Handler, Service, Repository.
- Бизнес-правила вынесены в Service layer.
- SQL запросы инкапсулированы в Repository layer.
- Dependency Injection через Depends() обеспечивает тестируемость.
- Конфигурация вынесена в переменные окружения.
- Данные сохраняются в SQLite и переживают перезапуск контейнера.
- Все ошибки обрабатываются централизованно через exception handlers.
- Логирование ведётся на уровне Service layer.

## Остановка контейнера

docker compose down