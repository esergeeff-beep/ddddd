"""
Утилиты для обработки сетевых ошибок и повторных попыток
"""
import asyncio
import logging
from functools import wraps
from typing import Callable, TypeVar, Any
from aiohttp import ClientError

logger = logging.getLogger(__name__)

T = TypeVar('T')


def async_retry(
    max_attempts: int = 3,
    delays: list = None,
    exceptions: tuple = (ClientError, ConnectionError, OSError)
):
    """
    Декоратор для повторной попытки выполнения асинхронной функции

    Args:
        max_attempts: Максимальное количество попыток
        delays: Список задержек в секундах между попытками
        exceptions: Кортеж исключений для обработки
    """
    if delays is None:
        delays = [1, 2, 5]  # 1 секунда, потом 2, потом 5

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            last_exception = None

            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        delay = delays[attempt] if attempt < len(delays) else delays[-1]
                        logger.warning(
                            f"Попытка {attempt + 1}/{max_attempts} не удалась: {e}. "
                            f"Повтор через {delay} сек..."
                        )
                        await asyncio.sleep(delay)
                    else:
                        logger.error(f"Все {max_attempts} попыток не удались!")

            raise last_exception

        return wrapper
    return decorator


async def safe_send_message(message_func, *args, max_retries=3, **kwargs):
    """
    Безопасная отправка сообщения с retry

    Args:
        message_func: Функция отправки (например, message.answer)
        max_retries: Количество попыток
        *args, **kwargs: Аргументы для функции отправки
    """
    for attempt in range(max_retries):
        try:
            # Просто вызываем message_func с переданными аргументами
            return await message_func(*args, **kwargs)
        except Exception as e:
            if attempt < max_retries - 1:
                delay = (attempt + 1) * 2  # 2, 4, 6 секунд
                logger.warning(f"Ошибка отправки (попытка {attempt + 1}): {e}. Повтор через {delay} сек...")
                await asyncio.sleep(delay)
            else:
                logger.error(f"Не удалось отправить сообщение после {max_retries} попыток: {e}")
                raise


async def safe_send_video(bot, chat_id: int, video, caption: str = None, **kwargs):
    """
    Безопасная отправка видео с retry и увеличенным таймаутом

    Args:
        bot: Экземпляр бота
        chat_id: ID чата
        video: Видео файл
        caption: Подпись
        **kwargs: Дополнительные параметры
    """
    for attempt in range(3):
        try:
            return await bot.send_video(
                chat_id=chat_id,
                video=video,
                caption=caption,
                timeout=60,  # Увеличенный таймаут
                **kwargs
            )
        except Exception as e:
            if attempt < 2:
                delay = (attempt + 1) * 3
                logger.warning(f"Ошибка отправки видео (попытка {attempt + 1}): {e}. Повтор через {delay} сек...")
                await asyncio.sleep(delay)
            else:
                logger.error(f"Не удалось отправить видео: {e}")
                # Если не удалось отправить видео, пробуем отправить как файл
                try:
                    logger.info("Пробуем отправить как файл...")
                    return await bot.send_document(
                        chat_id=chat_id,
                        document=video,
                        caption=caption,
                        timeout=60
                    )
                except Exception as e2:
                    logger.error(f"Не удалось отправить даже как файл: {e2}")
                    raise
