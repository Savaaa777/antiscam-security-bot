"""
Anti-Fraud Telegram Bot - Main Entry Point
Production-grade bot for detecting online fraud in Ukraine
"""
import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from config.settings import settings
from bot.handlers.main_handler import create_bot_and_dispatcher
from utils.http_client import HTTPClient

# Configure structured logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper()),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ]
)

logger = logging.getLogger(__name__)


async def set_bot_commands(bot: Bot):
    """Set bot command menu"""
    commands = [
        BotCommand(command="start", description="🚀 Почати роботу"),
        BotCommand(command="help", description="📖 Довідка"),
        BotCommand(command="stats", description="📊 Моя статистика"),
        BotCommand(command="examples", description="📌 Приклади"),
    ]
    await bot.set_my_commands(commands)


async def on_startup(bot: Bot):
    logger.info("🚀 Anti-Fraud Bot starting up...")
    await set_bot_commands(bot)
    
    # Notify admin if configured
    logger.info("✅ Bot started successfully")


async def on_shutdown(bot: Bot):
    logger.info("🛑 Shutting down...")
    await HTTPClient.close()
    await bot.session.close()
    logger.info("Bot shut down cleanly")


async def main():
    logger.info("Initializing Anti-Fraud Bot...")
    logger.info(f"Environment: {settings.APP_ENV}")
    
    bot, dp = await create_bot_and_dispatcher()
    
    # Register startup/shutdown
    dp.startup.register(lambda: on_startup(bot))
    dp.shutdown.register(lambda: on_shutdown(bot))
    
    try:
        logger.info("Starting polling...")
        await dp.start_polling(
            bot,
            allowed_updates=["message", "callback_query"],
            drop_pending_updates=True,
        )
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
    finally:
        await on_shutdown(bot)


if __name__ == "__main__":
    asyncio.run(main())
