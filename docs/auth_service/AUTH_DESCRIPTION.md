## Auth API

### Запуск

Запустить приложение из корня репозитория:
```shell
uv run --package auth-service uvicorn main:app_auth --app-dir services/auth --reload
```

После запуска:

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json

Импорты сервиса начинаются с `services.auth`. Поэтому в PyCharm папка
всего репозитория `spo-is` должна быть указана как Sources Root, а не `services/auth`.

### Переменные окружения

Для SQLite достаточно файла `../../../../.env`:

```dotenv
DB_TYPE=sqlite
DB_NAME=Authdb
```

Доступные параметры:

| Параметр | Описание |
|---|---|
| `DB_TYPE` | Тип БД, по умолчанию `sqlite` |
| `DB_NAME` | Имя файла SQLite или базы PostgreSQL, обязательный параметр |
| `DB_HOST` | Хост PostgreSQL |
| `DB_PORT` | Порт PostgreSQL |
| `DB_USER` | Пользователь PostgreSQL |
| `DB_PASS` | Пароль PostgreSQL |

Для PostgreSQL необходимо дополнительно установить драйвер `asyncpg`.

### Ручки

| Метод | Путь | Назначение |
|---|---|---|
| `POST` | `/users` | Создать пользователя |
| `GET` | `/users/{user_id}` | Получить пользователя |
| `DELETE` | `/users/{user_id}` | Деактивировать пользователя |
| `GET` | `/auth/providers` | Получить провайдеров |
| `POST` | `/auth/providers` | Создать провайдера |
| `GET` | `/users/{user_id}/sessions` | Получить сессии пользователя |
| `POST` | `/users/{user_id}/sessions` | Добавить сессию пользователю |
| `DELETE` | `/auth/sessions/{session_id}` | Отозвать сессию |
| `POST` | `/auth/sessions` | Создать новую сессию через `login` или `corporate_id` и пароль |
| `GET` | `/auth/sessions/current` | Найти пользователя по `provider` и `external_id` |
