"""
Модуль для парсинга видео из социальных сетей
"""
from .exceptions import *
from .base import BaseVideoDownloader
from .tiktok import TikTokDownloader
from .instagram import InstagramDownloader

__all__ = [
    'BaseVideoDownloader',
    'TikTokDownloader',
    'InstagramDownloader',
    'VideoDownloaderError',
    'ParseError',
    'VideoNotFoundError',
    'AccessDeniedError',
    'InvalidURLError',
    'RateLimitError'
]
