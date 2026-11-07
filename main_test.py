import os
import sys
import logging
import asyncio

from dotenv import load_dotenv

from aiogram import Bot
from aiogram import Router, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message


load_dotenv()
TOKEN = os.getenv('BOT_TOKEN')
dp = Dispatcher()


@dp.message(CommandStart())
async def answer_on_start(ms: Message):
    await ms.answer("eeee Helloooo woooorrlllddddddddd!!!!")


async def main():
    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())