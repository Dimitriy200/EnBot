import asyncio
from dotenv import load_dotenv

# Клавиатуры читают MINI_APP_URL при импорте.
load_dotenv()

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

import db
from scheduler import setup_scheduler
from handlers import cards, dialog, common

from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

import os

import logging
logging.basicConfig(level=logging.INFO)


TOKEN=os.getenv("TOKEN")

async def setup_bot_commands(bot):
    from aiogram.types import BotCommand, BotCommandScopeDefault
    await bot.set_my_commands([
        BotCommand(command="start", description="Начать"),
        BotCommand(command="app", description="Открыть Mini App 📱"),
        BotCommand(command="cards", description="Карточки в чате"),
        BotCommand(command="add", description="Добавить слово"),
        BotCommand(command="chat", description="Диалог на английском"),
    ], scope=BotCommandScopeDefault())

async def main():
    await db.init()
    bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    storage = MemoryStorage()                 # в продакшене — RedisStorage
    dp = Dispatcher(storage=storage)

    # Порядок важен: сначала роутеры с FSM-состояниями, «слушатель» последним
    dp.include_router(cards.router)
    dp.include_router(dialog.router)
    dp.include_router(common.router)

    scheduler = setup_scheduler(bot)
    scheduler.start()
    try:
        await setup_bot_commands(bot)
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
