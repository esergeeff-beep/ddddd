"""
Базовый класс для парсеров видео
"""
import time
import random
from abc import ABC, abstractmethod
from typing import Dict
import requests

from .exceptions import ParseError


class BaseVideoDownloader(ABC):
    """Базовый класс для скачивания видео"""

    def __init__(self):
        self.session = requests.Session()
        self.timeout = 10
        self.max_retries = 3

    @abstractmethod
    def get_video_url(self, url: str) -> Dict:
        """
        Извлекает прямую ссылку на видео

        Returns:
            dict: {
                'video_url': str,       # Прямая ссылка на видео
                'thumbnail_url': str,   # Ссылка на превью (опционально)
                'description': str,     # Описание видео
                'author': str,          # Автор видео
                'title': str            # Заголовок
            }
        """
        pass

    @abstractmethod
    def validate_url(self, url: str) -> bool:
        """Проверяет валидность URL для платформы"""
        pass

    def download_video(self, video_url: str, save_path: str) -> bool:
        """
        Скачивает видео по прямой ссылке

        Args:
            video_url: Прямая ссылка на видео
            save_path: Путь для сохранения

        Returns:
            bool: Успешность скачивания
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(
                    video_url,
                    stream=True,
                    timeout=self.timeout,
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    with open(save_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                    return True
                else:
                    raise ParseError(f"HTTP {response.status_code}")

            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise ParseError(f"Failed after {self.max_retries} attempts: {e}")
                time.sleep(2 ** attempt)  # Экспоненциальная задержка

        return False

    def _get_headers(self) -> Dict[str, str]:
        """Возвращает заголовки для запроса"""
        from utils.user_agents import get_random_user_agent

        return {
            'User-Agent': get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
