## Auth API

### Запуск

Установить зависимости и запустить приложение из корня проекта:

```shell
uv sync
uv run fastapi dev
```

После запуска:

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json

### Переменные окружения

Для SQLite достаточно файла `.env`:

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
| `GET` | `/identity-providers` | Получить провайдеров |
| `POST` | `/identity-providers` | Создать провайдера |
| `GET` | `/users/{user_id}/identities` | Получить identities пользователя |
| `POST` | `/users/{user_id}/identities` | Добавить identity пользователю |
| `DELETE` | `/identities/{identity_id}` | Отозвать identity |
| `POST` | `/auth/identities` | Создать identity через `login` или `corporate_id` и пароль |
| `GET` | `/auth/identities` | Найти пользователя по `provider` и `external_id` |
| `DELETE` | `/auth/identities/{identity_id}` | Отозвать identity через auth API |
