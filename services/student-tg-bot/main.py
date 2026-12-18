import asyncio
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from handlers.main_handlers import main_router


load_dotenv()
TG_API_TOKEN: str | None = os.getenv("TG_API_TOKEN")


if TG_API_TOKEN:
    bot = Bot(token=TG_API_TOKEN)
else:
    raise ValueError("TG_API_TOKEN is not found")

dp = Dispatcher()
dp.include_router(main_router)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
