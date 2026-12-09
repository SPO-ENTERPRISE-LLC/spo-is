import asyncio
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from handlers.main_handlers import main_router
from http_client.auth import init_telegram_provider
from test.education_test_data import init_tasks, init_works, init_groups, init_subjects


load_dotenv()
TG_API_TOKEN: str | None = os.getenv("TG_API_TOKEN")


if TG_API_TOKEN:
    bot = Bot(token=TG_API_TOKEN)
else:
    raise ValueError("TG_API_TOKEN is not found")

dp = Dispatcher()
dp.include_router(main_router)


async def main():
    try:
        await init_telegram_provider()
        # await init_groups()
        # await init_subjects()
        # await init_works()
        # await init_tasks()
    except Exception as e:
        print(f"Warning: failed to init telegram provider: {e}")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
