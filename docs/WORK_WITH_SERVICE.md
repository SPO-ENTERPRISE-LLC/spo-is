# Работа с сервисом

## Как создать сервис в моно-репозитории

Чтобы создать сервис следует запустить uv init из корня

### Разберем на примере сервиса education

Создаем папку services/education

И делаем там init для uv
```
uv init --bare services/education
```

В pyproject.toml нового сервиса добавим постфикс `-service` к названию `education`

```
[project]
name = "education-service"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "asyncpg>=0.31.0",
    "fastapi>=0.141.1",
    "sqlalchemy>=2.0.54",
    "uvicorn>=0.53.0",
]
```


Зависимости устанавливаются вот так (пример):
```
uv add --package education-service fastapi
uv add --package education-service uvicorn
uv add --package education-service sqlalchemy
uv add --package education-service asyncpg
```

---

## Написание импортов

Для Jetbrains IDE имеет смысл указать папки микросервисов как `Sources root` через функцию `Mark Directory as`

Таким образом можно будет указывать импорты правильно

Неправильно:
```
from services.education.app.db.base import Base
```

Правильно:
```
from app.db.base import Base
```

Если указать папку сервиса (в примере: education) как sources root то IDE сможет корректно работать с проектом

---


## Запуск сервиса в своем окружении

В случае надобности сепарированного запуска конкретного сервиса в своем окружении, можно запустить его отдельно через uv

Предполагается, что внутри сервиса находится FastAPI приложение

```
uv run --package education-service uvicorn app.main:app --reload
```