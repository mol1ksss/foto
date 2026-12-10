import asyncio
import logging
from datetime import datetime, timezone, timedelta
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message

# --- НАСТРОЙКИ ---
BOT_TOKEN = "9039616066:AAF_WEJ6LJJJcr_Gmt4Y7l6HOOwv4SoRR9w"
CHANNEL_ID = -1006086805151
CUSTOM_TEXT = (
    "Фото батл на звёзды! \n\n"
    "5 реакций = 30⭐\n"
    "10 реакций = 75⭐\n"
    "15 реакций = 115⭐\n"
    "20 реакций = 175⭐\n"
    "30 реакций = 300⭐\n"
    "50 реакций = нфт \n\n"
    "Ссылка для участия - https://t.me/+nLaBXwxNAWA4OTIx"
)
# -----------------

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Московский часовой пояс (UTC+3)
MSK_TZ = timezone(timedelta(hours=3))

user_last_post_date = {}  # Хранит {user_id: "YYYY-MM-DD"} последней отправки по МСК
warned_albums = set()     # Чтобы бот не спамил ответом на каждое фото внутри одного альбома


def get_msk_date_str() -> str:
    """Возвращает текущую дату по МСК в формате ГГГГ-ММ-ДД."""
    return datetime.now(MSK_TZ).strftime("%Y-%m-%d")


def has_posted_today(user_id: int) -> bool:
    """Проверяет, отправлял ли пользователь фото сегодня по МСК."""
    return user_last_post_date.get(user_id) == get_msk_date_str()


# 1. Блокировка любых АЛЬБОМОВ (даже если там только фото)
@dp.message(F.media_group_id)
async def block_albums(message: Message):
    mg_id = message.media_group_id
    if mg_id not in warned_albums:
        warned_albums.add(mg_id)
        await message.answer("❌ Альбомы запрещены! Отправьте только 1 фотографию.")


# 2. Блокировка любых ВИДЕО и GIF
@dp.message(F.video | F.video_note | F.animation)
async def block_video(message: Message):
    await message.answer("❌ Видео и GIF запрещены! Отправьте только 1 фото.")


# 3. Прием и отправка ОДИНОЧНОГО ФОТО
@dp.message(F.photo)
async def handle_single_photo(message: Message):
    user_id = message.from_user.id

    if has_posted_today(user_id):
        await message.answer("У вас уже есть выложенная фотка")
        return

    await bot.send_photo(
        chat_id=CHANNEL_ID,
        photo=message.photo[-1].file_id,
        caption=CUSTOM_TEXT
    )
    # Записываем сегодняшнюю дату по МСК для пользователя
    user_last_post_date[user_id] = get_msk_date_str()
    await message.answer("✅ Фото успешно отправлено в канал!")


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
