# Education Service

Микросервис на базе FastAPI, SQLAlchemy 2.0 (async), PostgreSQL и Alembic. 
Включает домены: students, student_groups, subjects, works, tasks, submitted_tasks, files.

## Структура проекта
```
spo-is/                             
├── deploy/                          
│   └── docker/                     
│       └── docker-compose.yml       # Описание сервисов, PostgreSQL и healthcheck
|       └── education/    
|           ├── Dockerfile        # Многоэтапная сборка образа Python и установка uv
|           ├── compose.yml       # Композ в котором есть education api и education db
|           └── entrypoint.sh     # Скрипт входа контейнера, миграции и запуск API
├── services/                        
│   └── education/                   
│       ├── app/                   
│       │   ├── main.py              # Точка входа, создание приложения и подключение роутеров
│       │   ├── core/config.py       # Конфигурация и чтение переменных окружения
│       │   ├── db/                  # Подключение к базе данных и сессии
│       │   ├── models/              # SQLAlchemy-модели: Student, StudentGroup, Subject, Work, Task, SubmittedTask, File
│       │   ├── schemas/             # Pydantic-схемы для запросов и ответов
│       │   ├── repositories/        # Репозитории для доступа к данным
│       │   ├── services/            # Сервисный слой и бизнес-логика
│       │   └── api/                 # Роутеры и эндпоинты API
│       ├── scripts/                
│       │   └── api_test.sh          # Скрипт запуска интеграционных тестов API
│       ├── alembic.ini              # Настройки Alembic
│       ├── pyproject.toml          
│       └── .env.example             
└── Makefile                         
```
## Запуск в Docker

Все команды выполняются из корневой директории spo-is.

Подготовка конфигурации:
```bash
cp services/education/.env.example services/education/.env
```

Запуск контейнеров через Makefile:
```bash
make up
```

Запуск контейнеров напрямую через Docker Compose:
```bash
docker compose -f deploy/docker/docker-compose.yml up --build -d
```

При старте контейнер education-api ожидает готовности базы данных PostgreSQL, автоматически переходит в рабочую директорию сервиса и применяет миграции через alembic upgrade head перед запуском uvicorn.

Управление инфраструктурой:
```bash
make logs      # просмотр логов контейнера api
make down      # остановка и удаление контейнеров
make reset     # полная остановка с удалением томов базы данных
```

## Тестирование

Автоматический запуск сквозных интеграционных тестов внутри изолированной сети контейнера:
```bash
make test
```

Прямой вызов тестов внутри контейнера через Docker Compose:
```bash
docker compose -f deploy/docker/docker-compose.yml --env-file services/education/.env exec education-api bash services/education/scripts/api_test.sh
```

Интерактивная документация API доступна по адресу: http://localhost:8000/docs
Сценарии ручной проверки с примерами curl-команд находятся в файле docs/API_TESTING.md.

## Генерация миграций при изменении моделей

Автоматическое создание файлов миграций Alembic с пробросом тома в контейнер:
```bash
docker compose -f deploy/docker/docker-compose.yml --env-file services/education/.env run --rm -v "\${PWD}/services/education/app/db/migrations/versions:/app/services/education/app/db/migrations/versions" education-api alembic revision --autogenerate -m "описание_миграции"
```

## Локальная разработка без Docker

Команды выполняются из директории services/education.

```bash
cd services/education
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```