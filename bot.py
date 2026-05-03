import os
import random
import asyncio
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from aiogram.filters import Command
from aiogram import F
from dotenv import load_dotenv

from db import get_user, save_user

load_dotenv()

print(os.getenv("BOT_TOKEN"))
bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher()

COOLDOWN = timedelta(hours=24)

keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🎭 Мем дня", callback_data="get_meme")]
])


@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Нажми кнопку, чтобы получить мем дня", reply_markup=keyboard)


def format_time(td):
    hours = td.seconds // 3600
    minutes = (td.seconds % 3600) // 60
    return f"{hours}ч {minutes}м"


async def send_meme(chat_id):
    memes = os.listdir("memes")
    meme_path = os.path.join("memes", random.choice(memes))
    photo = FSInputFile(meme_path)
    await bot.send_photo(chat_id, photo)


@dp.callback_query(F.data == "get_meme")
async def handle_meme(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    now = datetime.utcnow()

    user = get_user(user_id)

    if not user:
        save_user(user_id, now.isoformat())
        await send_meme(callback.from_user.id)
        return

    last_claim = datetime.fromisoformat(user[0])

    if now - last_claim >= COOLDOWN:
        save_user(user_id, now.isoformat())
        await send_meme(callback.from_user.id)
    else:
        remaining = COOLDOWN - (now - last_claim)
        await callback.message.answer(
            f"⏳ Следующий мем через: {format_time(remaining)}"
        )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())