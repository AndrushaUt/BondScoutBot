import logging
import asyncio

from aiogram import Bot, Dispatcher

from src.core.config import Config
from src.bot.handlers import register_handlers

logger = logging.getLogger(__name__)


async def main() -> None:
    logger.info("Starting bot")
    bot = Bot(token=Config.TELEGRAM_BOT_TOKEN)
    dp = Dispatcher()
    register_handlers(dp)
    
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types(), handle_signals=False)
    except Exception as e:
        logger.error(f"Bot error: {e}")
        raise
    finally:
        await bot.session.close()
        logger.info("Bot stopped")

