"""
Тестовый скрипт для проверки работы бота
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 50)
print("ТЕСТИРОВАНИЕ БОТА")
print("=" * 50)

# Проверка переменных окружения
print("\n1. Проверка переменных окружения:")
bot_token = os.getenv('BOT_TOKEN')
rapidapi_key = os.getenv('RAPIDAPI_KEY')

if bot_token and bot_token != 'your_bot_token_here':
    print(f"   BOT_TOKEN: {'*' * 10}{bot_token[-4:]}")
else:
    print("   BOT_TOKEN: НЕ НАСТРОЕН ❌")

if rapidapi_key and rapidapi_key != 'your_rapidapi_key_here':
    print(f"   RAPIDAPI_KEY: {'*' * 10}{rapidapi_key[-4:]}")
    print("   -> Будет использоваться RapidAPI")
else:
    print("   RAPIDAPI_KEY: НЕ НАСТРОЕН")
    print("   -> Будет использоваться HTML-парсинг (fallback)")

# Проверка импортов
print("\n2. Проверка импортов:")
try:
    from downloaders.tiktok_api import TikTokAPIDownloader
    from downloaders.instagram_api import InstagramAPIDownloader
    from downloaders.tiktok import TikTokDownloader
    from downloaders.instagram import InstagramDownloader
    print("   Все модули импортированы успешно ✅")
except Exception as e:
    print(f"   Ошибка импорта: {e} ❌")

# Проверка видео процессора
print("\n3. Проверка VideoProcessor:")
try:
    from services.video_processor import VideoProcessor
    from aiogram import Bot

    # Создаём тестовый процессор
    api_key = os.getenv('RAPIDAPI_KEY')
    if api_key and api_key != 'your_rapidapi_key_here':
        print("   Создаём VideoProcessor с RapidAPI...")
        processor = VideoProcessor(bot=None, use_api=True, api_key=api_key)
    else:
        print("   Создаём VideoProcessor с HTML-парсингом...")
        processor = VideoProcessor(bot=None, use_api=False)

    print("   VideoProcessor создан успешно ✅")
except Exception as e:
    print(f"   Ошибка: {e} ❌")

# Тестовые ссылки
print("\n4. Тестовые ссылки для проверки:")
print("   TikTok: https://www.tiktok.com/@user/video/123")
print("   Instagram: https://www.instagram.com/reel/ABC/")

print("\n" + "=" * 50)
print("ГОТОВО К ЗАПУСКУ БОТА!")
print("=" * 50)
print("\nДля запуска бота выполните:")
print("   cd telegram_bot")
print("   python main.py")
print("\nОстановить: Ctrl+C")
