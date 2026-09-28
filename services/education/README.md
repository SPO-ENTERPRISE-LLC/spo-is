# Education Service

FastAPI + SQLAlchemy 2.0 (async) + PostgreSQL + Alembic.
Домены: students (groups), subjects (works), tasks (submitted_tasks), files.

## Структура

```
education/
├── app/
│   ├── main.py
│   ├── core/config.py           # настройки из .env
│   ├── db/                      # base, session, migrations (Alembic, миграция уже в репозитории)
│   ├── models/                  # SQLAlchemy модели 
│   ├── schemas/<domain>/        # Pydantic
│   ├── repositories/<domain>/   # доступ к БД
│   ├── services/<domain>/       # бизнес-логика
│   └── api/v1/<domain>/         # роутеры
├── scripts/api_test.sh          # автоматическая проверка API (curl)
├── docs/API_TESTING.md          # ручная проверка - все curl-команды
├── alembic.ini
├── pyproject.toml
└── .env.example
```

## Запуск в Docker

```bash
cd service/education
cp .env.example .env    
cd .. 
cd ..  
make up                  
```

Без make из корня:

```bash
docker compose -f deploy/docker/docker-compose.yml --env-file .env up --build -d
```

Контейнер `education-api` дожидается healthcheck'а Postgres и сам делает
`alembic upgrade head` перед стартом uvicorn.

```bash
make logs      # логи api
make down      # остановить 
make reset     # остановить и удалить данные БД
```

## Проверка

```bash
curl http://localhost:8000/health
make test                      # ./scripts/api_test.sh
```

Swagger: http://localhost:8000/docs. Подробно и вручную — `docs/API_TESTING.md`.

## Новая миграция после изменения моделей

```bash
docker compose -f deploy/docker/docker-compose.yml --env-file .env run --rm \
  -v "$PWD/app/db/migrations/versions:/app/app/db/migrations/versions" \
  api alembic revision --autogenerate -m "описание"
```

## Локально без Docker

```bash
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```
