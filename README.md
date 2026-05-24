# Todo API — middle-level Python sample

Асинхронный REST-сервис менеджера задач: FastAPI + SQLAlchemy 2.0 (async) + Pydantic v2 +
JWT-аутентификация. Цель проекта — продемонстрировать структуру и инструментарий уровня
middle Python разработчика: чистая слоистая архитектура, типизация, валидация на границах,
тесты и контейнеризация.

## Стек

- **FastAPI** + **uvicorn** — HTTP-слой, OpenAPI из коробки
- **SQLAlchemy 2.0** (async) + **aiosqlite** — ORM и async-движок (легко переключается на Postgres)
- **Pydantic v2** + **pydantic-settings** — схемы и конфиг из переменных окружения
- **python-jose** + **passlib[bcrypt]** — JWT и хеширование паролей
- **pytest** + **pytest-asyncio** + **httpx (ASGI transport)** — изолированные тесты на чистой in-memory БД
- **ruff** + **mypy --strict** — линт и тайпчек
- **Docker** + **docker-compose** — упаковка для прод-окружения

## Архитектура

Слоистый дизайн со строгим направлением зависимостей `api → service → repository → model`:

```
app/
├── main.py            # FastAPI application factory, lifespan, обработчики ошибок
├── config.py          # настройки через pydantic-settings (.env)
├── database.py        # async engine / sessionmaker / Base
├── models.py          # SQLAlchemy ORM (User, Task)
├── schemas.py         # Pydantic input/output модели
├── security.py        # bcrypt + JWT
├── dependencies.py    # FastAPI Depends: settings, session, current_user
├── exceptions.py      # доменные исключения с http-status
├── logging_config.py
├── api/               # тонкие HTTP-роутеры
│   ├── router.py
│   ├── auth.py
│   └── tasks.py
├── repositories/      # доступ к БД (без бизнес-логики)
│   ├── users.py
│   └── tasks.py
└── services/          # бизнес-логика, транзакции
    ├── auth.py
    └── tasks.py
tests/                 # pytest-asyncio + httpx ASGI client, изолированные in-memory БД
```

## Запуск

### Локально

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
make run
```

Сервис поднимется на `http://localhost:8000`. Swagger UI — `/docs`, ReDoc — `/redoc`.

### Docker

```bash
JWT_SECRET=$(openssl rand -hex 32) docker compose up --build
```

## Примеры использования

```bash
# регистрация
curl -X POST localhost:8000/api/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"me@example.com","password":"supersecret123"}'

# вход — OAuth2 password flow
TOKEN=$(curl -s -X POST localhost:8000/api/auth/login \
  -d 'username=me@example.com&password=supersecret123' | jq -r .access_token)

# создать задачу
curl -X POST localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"title":"купить хлеб","priority":"high"}'

# список с фильтрами
curl "localhost:8000/api/tasks?done=false&priority=high" \
  -H "Authorization: Bearer $TOKEN"

# обновить
curl -X PATCH localhost:8000/api/tasks/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"done":true}'

# удалить
curl -X DELETE localhost:8000/api/tasks/1 -H "Authorization: Bearer $TOKEN"
```

## Качество кода

```bash
make test       # pytest -ra (юнит + интеграционные через ASGI)
make lint       # ruff check + ruff format --check
make typecheck  # mypy --strict
```

## Куда расти

- **Alembic** для миграций вместо `create_all`
- **Postgres** в `docker-compose` через `asyncpg` (просто меняется `DATABASE_URL`)
- Структурированные логи (`structlog`) и request-id middleware
- Rate limiting (`slowapi`) и настройка CORS под фронт
- CI (GitHub Actions): ruff + mypy + pytest на каждом PR
- Observability: OpenTelemetry трейсы и `/metrics` для Prometheus
