"""
Скрипт для запуска бота с полным логированием
"""
import logging
import sys
import asyncio
from datetime import datetime

# Настройка логирования
log_filename = f"bot_debug_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)
logger.info("=" * 60)
logger.info("ЗАПУСК БОТА С ЛОГИРОВАНИЕМ")
logger.info(f"Лог-файл: {log_filename}")
logger.info("=" * 60)

try:
    # Импортируем и запускаем бота
    import main
    logger.info("Бот успешно запущен")
    asyncio.run(main.main())
except Exception as e:
    logger.error(f"КРИТИЧЕСКАЯ ОШИБКА: {e}", exc_info=True)
    print(f"\n❌ Ошибка: {e}")
    print(f"📄 Подробности в файле: {log_filename}")
