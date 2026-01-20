import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import TELEGRAM_TOKEN
from handlers.ai_handlers import router as ai_router
from database import init_db  # ← Импорт здесь, реальный!

async def main():
    logging.basicConfig(level=logging.INFO)
    
    # Создаём таблицы в базе данных при каждом запуске бота
    await init_db()
    
    bot = Bot(token=TELEGRAM_TOKEN)
    dp = Dispatcher()
    
    dp.include_router(ai_router)  # Подключаем обработчики
    
    print("Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())