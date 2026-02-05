"""
Кастомные исключения для парсеров
"""


class VideoDownloaderError(Exception):
    """Базовое исключение для скачивания видео"""
    pass


class ParseError(VideoDownloaderError):
    """Ошибка парсинга страницы"""
    pass


class VideoNotFoundError(VideoDownloaderError):
    """Видео не найдено"""
    pass


class AccessDeniedError(VideoDownloaderError):
    """Доступ запрещён (аккаунт закрыт, ограничение региона)"""
    pass


class InvalidURLError(VideoDownloaderError):
    """Неверный формат URL"""
    pass


class RateLimitError(VideoDownloaderError):
    """Превышен лимит запросов"""
    pass
