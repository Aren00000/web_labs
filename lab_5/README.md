# Лабораторная работа №5: Тестирование API

## Цель работы

Написать unit-тесты для бизнес-логики и integration-тесты для API endpoints, использовать mocks для изоляции слоёв, проверить покрытие кода тестами.

## Стек технологий

- Язык программирования: Python 3.12
- Фреймворк: FastAPI + Uvicorn
- ORM: SQLAlchemy 2.0 (async)
- База данных: SQLite (aiosqlite)
- Тестирование: pytest, pytest-asyncio, httpx
- Mocks: unittest.mock (AsyncMock, MagicMock, patch)
- Покрытие: pytest-cov
- Контейнеризация: Docker, Docker Compose

## Уровни тестирования

| Уровень | Файл | Что тестирует | Инструменты |
|---------|------|---------------|-------------|
| Unit | tests/test_user_service.py | Бизнес-правила Service layer без БД | pytest, AsyncMock, MagicMock |
| Integration | tests/test_user_api.py | HTTP запросы через весь стек (Handler → Service) | httpx AsyncClient, patch |

## Структура тестов

tests/
├── __init__.py
├── conftest.py          # Фикстуры: mock_repo, user_service, client
├── test_user_service.py # Unit-тесты сервисного слоя
└── test_user_api.py     # Integration-тесты API endpoints

## Тестируемые сценарии

### Unit-тесты (test_user_service.py)

| Тест | Сценарий | Ожидаемый результат |
|------|----------|---------------------|
| test_create_success | Создание валидного пользователя | 201, вызван repo.create |
| test_create_duplicate_email | Повторный email | HTTPException 409 |
| test_create_admin_under_18 | Admin младше 18 лет | HTTPException 422 |
| test_delete_last_admin_forbidden | Удаление последнего админа | HTTPException 403 |
| test_delete_not_found | Удаление несуществующего | HTTPException 404 |
| test_delete_negative_id | Отрицательный ID | HTTPException 400 |

### Integration-тесты (test_user_api.py)

| Тест | Сценарий | Ожидаемый результат |
|------|----------|---------------------|
| test_get_users_empty | GET /users при пустой БД | 200, [] |
| test_get_user_by_id | GET /users/1 | 200, JSON с данными |
| test_create_user_success | POST /users с валидными данными | 201, JSON с id=1 |
| test_create_user_validation_error | POST /users с невалидными данными | 422 |
| test_delete_user_success | DELETE /users/1 | 204, вызван repo.delete |

## Использование mocks

- **Unit-тесты:** UserRepository полностью замокан через MagicMock + AsyncMock. Сервис тестируется изолированно от БД.
- **Integration-тесты:** Repository подменяется через patch("app.dependencies.get_user_repo"). HTTP-клиент (httpx) отправляет реальные запросы к приложению, но БД не используется.

## Инструкция по запуску

1. Перейти в директорию проекта:

cd lab_5

2. Запустить контейнер:

docker compose up --build

3. Запустить unit-тесты:

docker compose run --rm web pytest tests/test_user_service.py -v

4. Запустить integration-тесты:

docker compose run --rm web pytest tests/test_user_api.py -v

5. Запустить все тесты с проверкой покрытия:

docker compose run --rm web pytest tests/ --cov=app --cov-report=term-missing

## Результаты работы

### Скриншот 1 — Unit-тесты (бизнес-логика с моками)

![Unit-тесты](screens/unit_tests.png)

### Скриншот 2 — Integration-тесты (HTTP API с моками репозитория)

![Integration-тесты](screens/integration_tests.png)

### Скриншот 3 — Покрытие кода тестами

![Покрытие](screens/coverage.png)

- Написаны unit-тесты для Service layer с полным мокированием Repository.
- Написаны integration-тесты для API endpoints через httpx AsyncClient.
- Протестированы обычные сценарии (успешное создание, получение, удаление).
- Протестированы граничные сценарии (пустой список, отрицательный ID).
- Протестированы ошибочные сценарии (404, 409, 422, 403).
- Использованы AsyncMock, MagicMock и patch для изоляции зависимостей.
- Проверено покрытие кода через pytest-cov.

## Остановка контейнера

docker compose down