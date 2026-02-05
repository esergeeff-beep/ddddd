"""
Instagram Video Downloader через RapidAPI
Использует API вместо парсинга HTML для большей стабильности
"""
import requests
from typing import Dict
from .base import BaseVideoDownloader
from .exceptions import InvalidURLError, VideoNotFoundError, ParseError


class InstagramAPIDownloader(BaseVideoDownloader):
    """Скачиватель видео из Instagram через RapidAPI"""

    def __init__(self, api_key: str = None):
        super().__init__()
        self.api_key = api_key
        self.api_url = "https://instagram-reels-downloader2.p.rapidapi.com"

    def validate_url(self, url: str) -> bool:
        """Проверяет валидность URL Instagram"""
        patterns = [
            r'https?://(www\.)?instagram\.com/p/.*',
            r'https?://(www\.)?instagram\.com/reel/.*',
            r'https?://(www\.)?instagram\.com/tv/.*'
        ]

        import re
        for pattern in patterns:
            if re.match(pattern, url):
                return True
        return False

    def get_video_url(self, url: str) -> Dict:
        """
        Извлекает прямую ссылку на видео через RapidAPI

        Returns:
            dict: {
                'video_url': str,
                'thumbnail_url': str,
                'description': str,
                'author': str,
                'title': str
            }
        """
        if not self.validate_url(url):
            raise InvalidURLError(f"Invalid Instagram URL: {url}")

        if not self.api_key:
            raise ParseError("API key not provided. Please set RAPIDAPI_KEY in .env")

        try:
            # Формируем запрос к RapidAPI
            headers = {
                "X-RapidAPI-Key": self.api_key,
                "X-RapidAPI-Host": "instagram-reels-downloader2.p.rapidapi.com"
            }

            # Пробуем разные эндпоинты
            endpoints = [
                "/v1/reels",
                "/reels",
                "/downloader"
            ]

            response = None
            for endpoint in endpoints:
                try:
                    response = self.session.get(
                        f"{self.api_url}{endpoint}",
                        headers=headers,
                        params={"url": url},
                        timeout=self.timeout
                    )
                    if response.status_code == 200:
                        break
                except:
                    continue

            if response is None or response.status_code != 200:
                # Пробуем базовый запрос
                response = self.session.get(
                    self.api_url,
                    headers=headers,
                    params={"url": url},
                    timeout=self.timeout
                )

            if response.status_code == 404:
                raise VideoNotFoundError("Video not found (404). The video may be private or deleted.")
            elif response.status_code == 403:
                raise ParseError("API rate limit exceeded (500/month free). Please upgrade your plan.")
            elif response.status_code == 401:
                raise ParseError("Invalid API key. Check your RAPIDAPI_KEY.")
            elif response.status_code == 429:
                raise ParseError("Too many requests. Rate limit exceeded.")
            elif response.status_code != 200:
                raise ParseError(f"API error: HTTP {response.status_code}")

            data = response.json()

            # Проверяем разные форматы ответов
            video_url = None
            if 'data' in data:
                video_data = data['data']
                if isinstance(video_data, dict):
                    video_url = video_data.get('url') or video_data.get('video_url') or video_data.get('download_url')
                elif isinstance(video_data, list) and len(video_data) > 0:
                    video_url = video_data[0].get('url') or video_data[0].get('video_url')
            elif 'url' in data:
                video_url = data['url']
            elif 'video_url' in data:
                video_url = data['video_url']
            elif 'download_url' in data:
                video_url = data['download_url']

            if not video_url:
                raise VideoNotFoundError("Video URL not found in API response")

            return {
                'video_url': video_url,
                'thumbnail_url': data.get('thumbnail', data.get('cover', '')),
                'description': data.get('caption', data.get('description', 'Instagram Video')),
                'author': data.get('author', data.get('username', 'Unknown')),
                'title': data.get('title', 'Instagram Video')
            }

        except InvalidURLError:
            raise
        except VideoNotFoundError:
            raise
        except requests.exceptions.RequestException as e:
            raise ParseError(f"Network error: {str(e)}")
        except Exception as e:
            raise ParseError(f"Failed to fetch Instagram video: {str(e)}")
