import asyncio
import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from handlers import start, channels, settings, posts
from middleware.force_join import ForceJoinMiddleware
import db

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Logging setup 
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),  # terminal
        logging.FileHandler("taggerbot.log"),  # file
    ],
)
logger = logging.getLogger(__name__)


async def main():
    db.init_db()

    bot = Bot(
        token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )
    dp = Dispatcher()

    # Force join middleware — applies to all user messages
    dp.message.middleware(ForceJoinMiddleware())

    dp.include_router(start.router)
    dp.include_router(channels.router)
    dp.include_router(settings.router)
    dp.include_router(posts.router)

    logger.info("TaggerBot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
