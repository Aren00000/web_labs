# Лабораторная работа №7: Транзакции и оптимизация запросов

## Цель работы

Реализовать атомарные транзакции с откатом, обработку конкурентных изменений через оптимистичную блокировку, добавить индексы, устранить N+1 проблему и настроить анализ медленных запросов.

## Стек технологий

- Язык программирования: Python 3.12
- Фреймворк: FastAPI + Uvicorn
- ORM: SQLAlchemy 2.0 (async)
- База данных: SQLite (aiosqlite)
- Миграции: Alembic
- Аутентификация: JWT (PyJWT), bcrypt
- Контейнеризация: Docker, Docker Compose

## Транзакции

Перевод средств POST /transfers выполняется в одной транзакции:

1. Списание у отправителя (атомарный UPDATE с проверкой баланса).
2. Зачисление получателю.
3. Запись в таблицу transfers.
4. COMMIT, если все шаги успешны.

Если любой шаг падает (получатель не найден, недостаточно средств) — ROLLBACK: списание отменяется, запись о переводе не создаётся. Владеет транзакцией Service слой: репозиторий делает только flush, сервис делает commit или rollback.

Проверка отката: перевод несуществующему пользователю возвращает 404, баланс отправителя не меняется.

## Конкурентные изменения (оптимистичная блокировка)

У пользователя есть поле version. Обновление профиля требует передать текущую версию:

UPDATE users SET bio = ?, version = version + 1 WHERE id = ? AND version = ?

Если версия устарела (кто-то уже изменил запись) — rowcount = 0 и сервер возвращает 409 Conflict. Потерянные обновления невозможны.

Списание баланса тоже защищено от гонок атомарным условием:

UPDATE users SET balance = balance - ? WHERE id = ? AND balance >= ?

## Индексы

Миграция 0004 создаёт индексы:

| Индекс                  | Таблица   | Колонка  |
|-------------------------|-----------|----------|
| idx_users_role          | users     | role     |
| idx_posts_user_id       | posts     | user_id  |
| idx_transfers_from_id   | transfers | from_id  |
| idx_transfers_to_id     | transfers | to_id    |

Эндпоинт GET /debug/explain показывает план SQLite:

- без индекса: SCAN users (полное сканирование таблицы)
- с индексом: SEARCH users USING INDEX idx_users_role (role=?)

## N+1 проблема

GET /posts/slow — для каждого поста выполняется отдельный запрос автора: 1 + N запросов.
GET /posts/fast — авторы загружаются одним дополнительным запросом через selectinload: 2 запроса.

Оба эндпоинта возвращают query_count с реальным числом SQL-запросов. При 4 постах: slow = 5, fast = 2.

## Анализ медленных запросов

SQLAlchemy event listener измеряет время каждого запроса. Если время превышает APP_SLOW_QUERY_MS — в лог пишется SLOW QUERY с текстом запроса и длительностью. GET /debug/explain также замеряет время 50 выполнений запроса.

## Миграции Alembic

| Ревизия | Описание                                        |
|---------|-------------------------------------------------|
| 0001    | Таблица users                                   |
| 0002    | Колонка bio                                     |
| 0003    | Колонки balance и version                       |
| 0004    | Таблицы posts, transfers и 4 индекса            |

Применяются автоматически при старте контейнера.

## Эндпоинты API

| Метод  | Путь             | Описание                              | Статус-коды       |
|--------|------------------|---------------------------------------|-------------------|
| POST   | /auth/register   | Регистрация (balance=1000, version=1) | 201, 409, 422     |
| POST   | /auth/login      | Логин, JWT                            | 200, 401          |
| GET    | /auth/me         | Текущий пользователь                  | 200, 401          |
| PUT    | /users/me        | Профиль с проверкой version           | 200, 401, 409, 422|
| POST   | /transfers       | Перевод в транзакции                  | 201, 400, 404, 422|
| GET    | /transfers       | Мои переводы                          | 200, 401          |
| POST   | /users/me/posts  | Создать пост                          | 201, 401, 422     |
| GET    | /posts/slow      | Список постов с N+1                   | 200, 401          |
| GET    | /posts/fast      | Список постов через selectinload      | 200, 401          |
| GET    | /debug/explain   | План запроса с индексом и без         | 200               |

## Инструкция по запуску

1. Перейти в директорию проекта:

cd lab_7

2. Собрать и запустить (миграции применятся автоматически):

docker compose up --build

3. Документация:

http://localhost:8000/docs

## Примеры запросов

Перевод (подставить токен вместо TOKEN):

curl -X POST http://localhost:8000/transfers -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d "{\"to_id\":2,\"amount\":300}"

Обновление профиля с версией:

curl -X PUT http://localhost:8000/users/me -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" -d "{\"version\":1,\"bio\":\"First update\"}"

Сравнение N+1:

curl http://localhost:8000/posts/slow -H "Authorization: Bearer TOKEN"
curl http://localhost:8000/posts/fast -H "Authorization: Bearer TOKEN"

План запроса:

curl "http://localhost:8000/debug/explain?role=user"

История миграций:

docker compose run --rm web alembic history

## Результаты работы

### Скриншот 1 — Транзакция и откат (баланс не изменился после ошибки)

![Транзакции](screens/transactions.png)

### Скриншот 2 — Оптимистичная блокировка (409 при устаревшей версии)

![Конкурентность](screens/concurrency.png)

### Скриншот 3 — N+1: query_count 5 против 2

![N+1](screens/n_plus_one.png)

### Скриншот 4 — План запроса: SCAN против SEARCH USING INDEX

![Индексы](screens/indexes.png)

### Скриншот 5 — Миграции Alembic (4 ревизии)

![Миграции](screens/migrations.png)

### Скриншот 6 — Логи SQL и SLOW QUERY

![Логи](screens/logs.png)

- Переводы выполняются атомарно: при ошибке полный откат, деньги не теряются.
- Конкурентные изменения обрабатываются оптимистичной блокировкой (version, 409).
- Списание баланса защищено атомарным UPDATE с условием.
- Добавлены 4 индекса, план запроса изменился с SCAN на SEARCH USING INDEX.
- N+1 устранена через selectinload: 5 запросов сократились до 2.
- Медленные запросы логируются через event listener с порогом APP_SLOW_QUERY_MS.
- Схема БД развивается через миграции Alembic (0001-0004).

## Остановка контейнера

docker compose down