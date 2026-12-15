# Описание
Это телеграмм бот, представляющий собой файлообменник, который позволяет его пользователям загружать файлы, смотреть описание и подробности лабораторных работ, смотреть их дедлайны. 

Он работает с backend оболочками сервисов `auth` и `education`, с помощью которых и сохраняет данные от пользователя.

# Подготовка к запуску
Для успешного запуска **необходимо** предварительно **настроить vpn или proxy**. Без них телеграмм бот не будет работать в РФ. Если будут использоваться `xray`-конфиги, то нужно запускать 
```
uv run --project services/student-tg-bot python services/student-tg-bot/main_xray.py
```

Если же используется `vpn`:
```
uv run --project services/student-tg-bot python services/student-tg-bot/main.py
```

# Установка
```
cp services/student-tg-bot/.env.example services/student-tg-bot/.env
```

Для запуска бота необходимо добавить токен телеграм бота через **BotFather** `/newbot` и сохранить в `.env` (поле `TG_API_TOKEN`). 

# Запуск
Для локальной проверки подготовьте пользователя, студента и задания по [инструкции в test/](test/README.md). В рабочем окружении для входа нужен зарегистрированный в Auth провайдер `telegram`.

Через `vpn`:
```
uv run --project services/student-tg-bot python services/student-tg-bot/main.py
```
Через `xray`:
```
uv run --project services/student-tg-bot python services/student-tg-bot/main_xray.py
```