from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from ai_client import get_grok_response
from database import init_db, get_user_data, update_photo_count, add_message_to_history
import os

router = Router()

PHOTO_DIR = "temp_photos"
os.makedirs(PHOTO_DIR, exist_ok=True)

@router.message(CommandStart())
async def cmd_start(message: Message):
    await init_db()  # Инициализируем DB при первом запуске
    await get_user_data(message.from_user.id, message.from_user.username or "unknown")
    await message.answer(
        "Салом, брат! 🔥\n"
        "Присылай фото с задачами — решаю 3 бесплатно в день.\n"
        "Текст тоже понимаем, дерзко отвечаю 😈"
    )

@router.message(F.photo)
async def handle_photo(message: Message):
    await message.bot.send_chat_action(message.chat.id, "typing")

    user = await get_user_data(message.from_user.id, message.from_user.username or "unknown")

    if not await update_photo_count(message.from_user.id):
        await message.answer("Лимит 3 фото в день исчерпан, брат 😤 Жди завтра или пополни (пока просто жди).")
        return

    photo = message.photo[-1]
    file = await message.bot.get_file(photo.file_id)
    photo_path = f"{PHOTO_DIR}/{photo.file_id}.jpg"
    await message.bot.download_file(file.file_path, photo_path)

    response = await get_grok_response(
        user_message=message.caption,
        photo_path=photo_path,
        user_id=message.from_user.id
    )

    await message.answer(response)

    os.remove(photo_path)  # Удаляем

@router.message(F.text)
async def handle_text(message: Message):
    if message.text.startswith('/'):
        await message.answer("Только /start знаю. Пиши текст или фото!")
        return

    await message.bot.send_chat_action(message.chat.id, "typing")

    response = await get_grok_response(
        user_message=message.text,
        user_id=message.from_user.id
    )

    await message.answer(response, disable_web_page_preview=True)

@router.message()
async def handle_other(message: Message):
    await message.answer("Пока только текст и фото понимаю 😅")