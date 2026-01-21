import logging
import asyncio

from aiogram import Bot, Dispatcher

from src.core.config import Config
from src.bot.handlers import register_handlers

logger = logging.getLogger(__name__)


async def main(shutdown_event: asyncio.Event = None) -> None:
    logger.info("Starting bot")
    bot = Bot(token=Config.TELEGRAM_BOT_TOKEN)
    dp = Dispatcher()
    register_handlers(dp)
    
    try:
        if shutdown_event:
            polling_task = asyncio.create_task(
                dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types(), handle_signals=False)
            )
            
            shutdown_task = asyncio.create_task(shutdown_event.wait())
            done, pending = await asyncio.wait(
                {polling_task, shutdown_task},
                return_when=asyncio.FIRST_COMPLETED
            )
            
            if shutdown_event.is_set():
                logger.info("Shutdown signal received, stopping polling...")
                polling_task.cancel()
                try:
                    await polling_task
                except asyncio.CancelledError:
                    logger.info("Polling cancelled successfully")
                    
                logger.info("Waiting for active operations to complete (max 30s)...")
                await asyncio.sleep(2)
                
        else:
            await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types(), handle_signals=False)
            
    except asyncio.CancelledError:
        logger.info("Polling cancelled")
    except Exception as e:
        logger.error(f"Bot error: {e}")
        raise
    finally:
        await bot.session.close()
        logger.info("Bot stopped")

