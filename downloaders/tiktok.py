"""
Парсер видео из TikTok
"""
import re
import time
import random
from typing import Dict
from bs4 import BeautifulSoup

from .base import BaseVideoDownloader
from .exceptions import InvalidURLError, VideoNotFoundError, ParseError


class TikTokDownloader(BaseVideoDownloader):
    """Скачиватель видео из TikTok"""

    def validate_url(self, url: str) -> bool:
        """Проверяет валидность URL TikTok"""
        patterns = [
            r'https?://(www\.)?tiktok\.com/@.*',
            r'https?://(www\.)?tiktok\.com/t/.*',
            r'https?://vm\.tiktok\.com/.*',
            r'https?://vt\.tiktok\.com/.*'
        ]

        for pattern in patterns:
            if re.match(pattern, url):
                return True
        return False

    def get_video_url(self, url: str) -> Dict:
        """
        Извлекает прямую ссылку на видео из TikTok

        Метод: парсинг HTML страницы с поиском тега <video>
        """
        if not self.validate_url(url):
            raise InvalidURLError(f"Invalid TikTok URL: {url}")

        try:
            # Добавляем случайную задержку
            time.sleep(random.uniform(0.5, 1.5))

            # Первый запрос для получения страницы
            headers = self._get_headers()
            response = self.session.get(url, headers=headers, timeout=self.timeout, allow_redirects=True)

            if response.status_code != 200:
                raise ParseError(f"HTTP {response.status_code}")

            # Парсим HTML
            soup = BeautifulSoup(response.text, 'html.parser')

            # Метод 1: Ищем тег video
            video_tag = soup.find('video')
            if video_tag and video_tag.get('src'):
                video_url = video_tag['src']

                # Извлекаем метаданные
                title = self._extract_title(soup)
                author = self._extract_author(soup)
                description = self._extract_description(soup)

                return {
                    'video_url': video_url,
                    'thumbnail_url': video_tag.get('poster', ''),
                    'description': description,
                    'author': author,
                    'title': title
                }

            # Метод 2: Ищем в скриптах (JSON данные)
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string and 'videoUrl' in script.string:
                    # Извлекаем URL через regex
                    match = re.search(r'"videoUrl":"([^"]+)"', script.string)
                    if match:
                        video_url = match.group(1).replace(r'\u0026', '&')
                        return {
                            'video_url': video_url,
                            'thumbnail_url': '',
                            'description': 'TikTok Video',
                            'author': 'Unknown',
                            'title': 'Video'
                        }

            raise VideoNotFoundError("Video URL not found in page")

        except InvalidURLError:
            raise
        except VideoNotFoundError:
            raise
        except Exception as e:
            raise ParseError(f"Failed to parse TikTok: {str(e)}")

    def _extract_title(self, soup) -> str:
        """Извлекает заголовок видео"""
        meta = soup.find('meta', property='og:title')
        return meta.get('content', 'TikTok Video') if meta else 'TikTok Video'

    def _extract_author(self, soup) -> str:
        """Извлекает автора видео"""
        meta = soup.find('meta', property='og:description')
        if meta:
            # TikTok пишет автора в description
            content = meta.get('content', '')
            if '@' in content:
                return content.split('@')[1].split()[0]
        return 'Unknown'

    def _extract_description(self, soup) -> str:
        """Извлекает описание"""
        meta = soup.find('meta', property='og:description')
        return meta.get('content', '') if meta else ''
