"""
Парсер видео из Instagram
"""
import re
import time
import json
from typing import Dict
from bs4 import BeautifulSoup

from .base import BaseVideoDownloader
from .exceptions import InvalidURLError, VideoNotFoundError, ParseError


class InstagramDownloader(BaseVideoDownloader):
    """Скачиватель видео из Instagram"""

    def validate_url(self, url: str) -> bool:
        """Проверяет валидность URL Instagram"""
        patterns = [
            r'https?://(www\.)?instagram\.com/p/.*',
            r'https?://(www\.)?instagram\.com/reel/.*',
            r'https?://(www\.)?instagram\.com/tv/.*'
        ]

        for pattern in patterns:
            if re.match(pattern, url):
                return True
        return False

    def get_video_url(self, url: str) -> Dict:
        """
        Извлекает прямую ссылку на видео из Instagram

        Метод: парсинг JSON данных из тега script[type="application/ld+json"]
        """
        if not self.validate_url(url):
            raise InvalidURLError(f"Invalid Instagram URL: {url}")

        try:
            # Задержка
            time.sleep(random.uniform(0.5, 1.5))

            headers = self._get_headers()
            headers['Accept-Language'] = 'en-US,en;q=0.9'

            response = self.session.get(url, headers=headers, timeout=self.timeout)

            if response.status_code != 200:
                raise ParseError(f"HTTP {response.status_code}")

            soup = BeautifulSoup(response.text, 'html.parser')

            # Метод 1: Ищем JSON-LD
            json_ld_script = soup.find('script', type='application/ld+json')
            if json_ld_script:
                try:
                    data = json.loads(json_ld_script.string)

                    # Instagram может вернуть массив или объект
                    if isinstance(data, list):
                        data = data[0]

                    video_url = data.get('contentUrl') or data.get('videoUrl')

                    if video_url:
                        return {
                            'video_url': video_url,
                            'thumbnail_url': data.get('thumbnailUrl', ''),
                            'description': data.get('caption', data.get('description', '')),
                            'author': data.get('author', {}).get('name', 'Unknown'),
                            'title': data.get('headline', 'Instagram Video')
                        }
                except (json.JSONDecodeError, KeyError):
                    pass

            # Метод 2: Ищем в мета-тегах
            video_meta = soup.find('meta', property='og:video')
            if video_meta and video_meta.get('content'):
                return {
                    'video_url': video_meta['content'],
                    'thumbnail_url': soup.find('meta', property='og:image').get('content', '') if soup.find('meta', property='og:image') else '',
                    'description': soup.find('meta', property='og:description').get('content', '') if soup.find('meta', property='og:description') else '',
                    'author': 'Instagram User',
                    'title': soup.find('meta', property='og:title').get('content', 'Video') if soup.find('meta', property='og:title') else 'Video'
                }

            # Метод 3: Парсим дополнительные скрипты
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string and ('video_url' in script.string or 'videoUrl' in script.string):
                    # Извлекаем через regex
                    match = re.search(r'"video_url":"([^"]+)"', script.string)
                    if not match:
                        match = re.search(r'"videoUrl":"([^"]+)"', script.string)

                    if match:
                        video_url = match.group(1).replace(r'\u0026', '&')
                        return {
                            'video_url': video_url,
                            'thumbnail_url': '',
                            'description': 'Instagram Video',
                            'author': 'Unknown',
                            'title': 'Video'
                        }

            raise VideoNotFoundError("Video URL not found in Instagram page")

        except InvalidURLError:
            raise
        except VideoNotFoundError:
            raise
        except Exception as e:
            raise ParseError(f"Failed to parse Instagram: {str(e)}")
