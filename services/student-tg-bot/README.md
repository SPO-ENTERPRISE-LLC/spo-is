# Установка
```cp services/student-tg-bot/.env.example services/student-tg-bot/.env```

Для запуска бота необходимо добавить токен телеграм бота через BotFather /newbot и сохранить в .env (поле TG_API_TOKEN). 

# Запуск

uv run --project services/student-tg-bot python services/student-tg-bot/main.py
