import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from dotenv import load_dotenv

from bot.domain.storage import Storage
from bot.handlers import get_handlers
from bot.infrastructure.postgres import StoragePostgres
from bot.middlewares.persist_update_and_ensure_user_exists import (
    PersistUpdateAndEnsureUserExistsMiddleware,
)

load_dotenv()


async def main() -> None:
    storage: Storage = StoragePostgres()

    redis_storage = RedisStorage.from_url(os.getenv("REDIS_URL"))

    bot = Bot(token=os.getenv("TELEGRAM_TOKEN"))

    dp = Dispatcher(storage=redis_storage)

    dp.update.outer_middleware(PersistUpdateAndEnsureUserExistsMiddleware(storage))

    routers = get_handlers()
    for router in routers:
        dp.include_router(router)

    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        print("\nBye!")
    finally:
        await redis_storage.close()
        if hasattr(storage, "close"):
            await storage.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
