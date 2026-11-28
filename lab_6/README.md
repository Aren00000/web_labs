# Лабораторная работа №6: Аутентификация и работа с базой данных

## Цель работы

Реализовать JWT-аутентификацию, хранение пользователей в SQLite с параметризованными запросами, миграции схемы через Alembic и профили пользователя.

## Стек технологий

- Язык программирования: Python 3.12
- Фреймворк: FastAPI + Uvicorn
- ORM: SQLAlchemy 2.0 (async)
- База данных: SQLite (aiosqlite)
- Миграции: Alembic
- Аутентификация: JWT (PyJWT), хеширование паролей bcrypt
- Контейнеризация: Docker, Docker Compose

## Как работает аутентификация

1. POST /auth/register — пароль хешируется bcrypt, пользователь сохраняется в БД.
2. POST /auth/login — сервер проверяет пароль, выдаёт JWT с id пользователя и сроком жизни 60 минут.
3. Клиент отправляет токен в заголовке Authorization: Bearer <token>.
4. Зависимость get_current_user декодирует токен, достаёт пользователя из БД и передаёт в handler.
5. Без токена или с невалидным токеном — 401. JWT stateless: сессии на сервере не хранятся, состояние передаётся в самом токене.

## Эндпоинты API

| Метод  | Путь          | Доступ          | Описание                     | Статус-коды       |
|--------|---------------|-----------------|------------------------------|-------------------|
| POST   | /auth/register| все             | Регистрация                  | 201, 409, 422     |
| POST   | /auth/login   | все             | Логин, получение JWT         | 200, 401          |
| GET    | /auth/me      | с токеном       | Текущий пользователь         | 200, 401          |
| GET    | /users        | с токеном       | Все пользователи             | 200, 401          |
| GET    | /users/{id}   | с токеном       | Пользователь по ID           | 200, 400, 401, 404|
| PUT    | /users/me     | с токеном       | Обновить свой профиль        | 200, 401, 422     |
| DELETE | /users/{id}   | только admin    | Удалить пользователя         | 204, 401, 403, 404|

## Модель данных User

| Поле            | Тип    | Описание                          |
|-----------------|--------|-----------------------------------|
| id              | int    | Первичный ключ                    |
| name            | string | 2-50 символов, без цифр           |
| email           | string | Уникальный, валидный формат       |
| age             | int    | 1-150                             |
| role            | string | admin, user или moderator         |
| hashed_password | string | bcrypt-хеш, пароль не хранится    |
| bio             | string | Описание профиля, до 500 символов |

## Миграции Alembic

| Ревизия | Описание                                  |
|---------|-------------------------------------------|
| 0001    | Создание таблицы users                    |
| 0002    | Добавление колонки bio (профиль)          |

Миграции применяются автоматически при старте контейнера:

alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000

Посмотреть историю и текущую версию:

docker compose run --rm web alembic history
docker compose run --rm web alembic current

## Параметризованные запросы

Все запросы к БД выполняются через SQLAlchemy с bind-параметрами. Значения не подставляются в SQL строку, а передаются отдельно. В логах (APP_DEBUG=true) видно:

SELECT users.id, users.name FROM users WHERE users.email = ?
[parameters: ('aren@test.com',)]

Это защита от SQL-инъекций.

## Конфигурация через переменные окружения

| Переменная              | Значение в docker-compose              | Описание                  |
|-------------------------|----------------------------------------|---------------------------|
| APP_DEBUG               | true                                   | Логирование SQL запросов  |
| APP_DB_URL              | sqlite+aiosqlite:///./data/users.db    | Подключение к БД          |
| APP_SECRET_KEY          | lab6-super-secret-key                  | Ключ подписи JWT          |
| APP_TOKEN_EXPIRE_MINUTES| 60                                     | Время жизни токена        |

## Инструкция по запуску

1. Перейти в директорию проекта:

cd lab_6

2. Собрать образ и запустить (миграции применятся автоматически):

docker compose up --build

3. Открыть документацию:

http://localhost:8000/docs

## Примеры запросов

Регистрация:

curl -X POST http://localhost:8000/auth/register -H "Content-Type: application/json" -d "{\"name\":\"Aren\",\"email\":\"aren@test.com\",\"password\":\"password123\",\"age\":20}"

Логин:

curl -X POST http://localhost:8000/auth/login -H "Content-Type: application/json" -d "{\"email\":\"aren@test.com\",\"password\":\"password123\"}"

Профиль с токеном (подставить access_token вместо TOKEN):

curl http://localhost:8000/auth/me -H "Authorization: Bearer TOKEN"

Обновление профиля:

curl -X PUT http://localhost:8000/users/me -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d "{\"bio\":\"Web developer\",\"age\":21}"

Удаление админом:

curl -X DELETE http://localhost:8000/users/1 -H "Authorization: Bearer ADMIN_TOKEN"

## Результаты работы

### Скриншот 1 — Регистрация и логин (получение JWT)

![Аутентификация](screenshots/auth.png)

### Скриншот 2 — Профиль: 401 без токена, 200 с токеном, обновление bio

![Профиль](screenshots/profile.png)

### Скриншот 3 — CRUD: список, 403 для обычного юзера, 204 для админа

![CRUD](screens/crud.png)

### Скриншот 4 — Миграции Alembic (history и current)

![Миграции](screens/migrations.png)

### Скриншот 5 — Параметризованные SQL запросы в логах

![SQL](screens/sql.png)

- Реализована JWT-аутентификация: регистрация, логин, защита эндпоинтов.
- Пароли хранятся только в виде bcrypt-хешей.
- CRUD операции работают с SQLite через SQLAlchemy.
- Все запросы параметризованы, SQL-инъекции невозможны.
- Схема БД управляется миграциями Alembic (0001 + 0002).
- Профиль пользователя расширяется через PUT /users/me.
- Данные сохраняются в Docker volume и переживают перезапуск контейнера.
- Разграничение прав: удаление только для admin (403 для остальных).

## Остановка контейнера

docker compose down