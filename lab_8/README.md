# Лабораторная работа №8: Nginx reverse proxy и безопасность

## Цель работы

Настроить Nginx как reverse proxy с раздачей статики и HTTPS, защитить приложение от SQL-инъекций, проверить разграничение прав доступа и настроить CORS.

## Стек технологий

- Язык программирования: Python 3.12
- Фреймворк: FastAPI + Uvicorn
- Веб-сервер: Nginx 1.27 (reverse proxy, статика, TLS)
- ORM: SQLAlchemy 2.0 (async), SQLite
- HTTPS: самоподписанный сертификат (openssl, RSA 2048)
- Безопасность: CORS, HSTS, security-заголовки, параметризованные запросы, RBAC
- Контейнеризация: Docker, Docker Compose

## Архитектура

Браузер -> Nginx (80/443) -> FastAPI (web:8000, не наружу)

| Запрос              | Кто обрабатывает                        |
|---------------------|-----------------------------------------|
| /static/*           | Nginx отдаёт файлы из папки static/     |
| /api/*              | Nginx проксирует на web:8000, срезая /api |
| / (HTTP)            | Nginx: 301 redirect на HTTPS            |
| / (HTTPS)           | Nginx: 302 на /static/index.html        |

Конфигурация проксирования передаёт оригинальные данные клиента:

proxy_set_header Host $host;
proxy_set_header X-Real-IP $remote_addr;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_set_header X-Forwarded-Proto $scheme;

## HTTPS

- Сертификат генерируется одноразово сервисом certgen (alpine + openssl) в папку certs/.
- Nginx слушает 443 с ssl_protocols TLSv1.2 TLSv1.3 и сильными шифрами.
- Весь HTTP-трафик (кроме /api и /static) редиректится на HTTPS (301).
- Самоподписанный сертификат: браузер покажет предупреждение, для лабы это ожидаемо.

## Заголовки безопасности

| Заголовок                   | Значение            | Назначение                          |
|-----------------------------|---------------------|-------------------------------------|
| Strict-Transport-Security   | max-age=31536000    | Браузер ходит только по HTTPS (HSTS)|
| X-Content-Type-Options      | nosniff             | Запрет подмены MIME-типа            |
| X-Frame-Options             | DENY                | Запрет встраивания во frame (clickjacking) |

Дополнительно: client_max_body_size 1m ограничивает размер запроса.

## CORS

Настроен CORSMiddleware в FastAPI:

- Разрешённые origins: http://localhost, http://localhost:8080 (через APP_CORS_ORIGINS)
- Методы: GET, POST, PUT, PATCH, DELETE
- allow_credentials: true

Проверка: preflight OPTIONS с Origin http://localhost:8080 возвращает access-control-allow-origin, с Origin http://evil.com заголовка нет — браузер такой запрос заблокирует.

## Защита от SQL-инъекций

Все запросы к БД идут через SQLAlchemy с bind-параметрами: значения передаются отдельно от текста запроса и не могут изменить его структуру. Демонстрация: GET /users/search?q= с payload ' OR '1'='1 возвращает пустой список, а в логах видно, что payload ушёл как обычный параметр ('%\' OR \'1\'=\'1%',).

## Проверка прав доступа (RBAC)

| Действие                  | role=user | role=admin |
|---------------------------|-----------|------------|
| GET /users, /auth/me      | 200       | 200        |
| PUT /users/me             | 200       | 200        |
| DELETE /users/{id}        | 403       | 204        |

Роль хранится в JWT-защищённой записи БД, проверяется в Service-слое.

## Статические файлы

Nginx отдаёт static/index.html и прочие файлы напрямую, без обращения к FastAPI. Страница демонстрирует работу reverse proxy: кнопки вызывают /api/auth/login и /api/users через Nginx.

## Инструкция по запуску

1. Перейти в директорию проекта:

cd lab_8

2. Сгенерировать самоподписанный сертификат:

docker compose run --rm certgen

3. Запустить web + nginx:

docker compose up --build

4. Адреса:

https://localhost/static/index.html — статика через Nginx
https://localhost/api/... — API через reverse proxy
http://localhost:8000/docs — Swagger напрямую (отладка)

## Примеры запросов

Регистрация и логин через Nginx:

curl -X POST http://localhost/api/auth/register -H "Content-Type: application/json" -d "{\"name\":\"Aren\",\"email\":\"aren@test.com\",\"password\":\"password123\",\"age\":20}"
curl -X POST http://localhost/api/auth/login -H "Content-Type: application/json" -d "{\"email\":\"aren@test.com\",\"password\":\"password123\"}"

Поиск с инъекцией (вернёт пустой список):

curl "http://localhost/api/users/search?q=%27%20OR%20%271%27%20%3D%20%271" -H "Authorization: Bearer TOKEN"

Preflight CORS:

curl -i -X OPTIONS http://localhost:8000/auth/login -H "Origin: http://localhost:8080" -H "Access-Control-Request-Method: POST"

Заголовки безопасности:

curl -k -I https://localhost/static/index.html

## Результаты работы

### Скриншот 1 — Reverse proxy: HTTP и HTTPS отдают один ответ

![Proxy](screens/proxy.png)

### Скриншот 2 — Статика Nginx + работа API из браузера

![Статика](screens/static.png)

### Скриншот 3 — Redirect на HTTPS и security-заголовки

![Headers](screens/headers.png)

### Скриншот 4 — SQL-инъекция не проходит (пустой ответ)

![SQLi](screens/sqli.png)

### Скриншот 5 — RBAC: 403 для user, 204 для admin

![Roles](screens/roles.png)

### Скриншот 6 — CORS: разрешённый и запрещённый origin

![CORS](screens/cors.png)

- Nginx настроен как reverse proxy: /api/ проксируется на FastAPI, /static/ отдаётся напрямую.
- HTTPS с самоподписанным сертификатом, TLS 1.2/1.3, HTTP редиректится на HTTPS.
- Добавлены HSTS, X-Content-Type-Options, X-Frame-Options, ограничение размера тела.
- CORS разрешает только заданные origins, чужие origins блокируются.
- SQL-инъекции невозможны: все запросы параметризованы, payload уходит как значение параметра.
- Права доступа проверены: удаление только для admin (403 для остальных ролей).
- Статическая страница работает через Nginx и обращается к API через proxy.

## Остановка контейнеров

docker compose down