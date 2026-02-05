"""
Сервис обработки видео (скачивание + отправка + удаление)
"""
import os
import time
import asyncio
import tempfile
from typing import Dict
from aiogram import Bot
from aiogram.types import InputFile

# Импортируем API-клиенты (приоритет) и парсеры (fallback)
from downloaders.tiktok_api import TikTokAPIDownloader
from downloaders.instagram_api import InstagramAPIDownloader
from downloaders.tiktok import TikTokDownloader
from downloaders.instagram import InstagramDownloader
from downloaders.exceptions import VideoDownloaderError
from utils.retry_helpers import safe_send_video


class VideoProcessor:
    """Обработка видео: скачать → отправить → удалить"""

    def __init__(self, bot: Bot, use_api: bool = True, api_key: str = None):
        """
        Args:
            bot: Telegram бот
            use_api: Использовать RapidAPI (True) или HTML-парсинг (False)
            api_key: RapidAPI ключ (если None, берется из .env)
        """
        self.bot = bot
        self.use_api = use_api
        self.api_key = api_key or os.getenv('RAPIDAPI_KEY')

        if self.use_api and self.api_key and self.api_key != 'your_rapidapi_key_here':
            # Используем RapidAPI
            print("✅ Используем RapidAPI для скачивания")
            self.tiktok_downloader = TikTokAPIDownloader(api_key=self.api_key)
            self.instagram_downloader = InstagramAPIDownloader(api_key=self.api_key)
        else:
            # Fallback на HTML-парсинг
            print("⚠️ Используем HTML-парсинг (API не настроен)")
            self.tiktok_downloader = TikTokDownloader()
            self.instagram_downloader = InstagramDownloader()

    async def process_video(
        self,
        user_id: int,
        url: str
    ) -> Dict:
        """
        Полный цикл обработки видео

        Args:
            user_id: ID пользователя
            url: URL видео

        Returns:
            dict: {
                'success': bool,
                'error': str,
                'processing_time': float,
                'video_size': int
            }
        """
        start_time = time.time()
        video_path = None

        try:
            # 1. Определяем платформу и получаем прямую ссылку
            print(f"🔍 Step 1: Getting video info from {url}")
            video_info = await self._get_video_info(url)
            video_url = video_info['video_url']
            print(f"✅ Video URL obtained: {video_url[:50]}...")

            # 2. Скачиваем во временный файл
            print(f"⬇️ Step 2: Downloading video...")
            video_path = await self._download_video(video_url)
            print(f"✅ Video downloaded to: {video_path}")

            # 3. Получаем размер файла
            file_size = os.path.getsize(video_path)
            print(f"📦 File size: {file_size / 1024 / 1024:.2f} MB")

            # 4. Отправляем пользователю как видео
            print(f"📤 Step 4: Sending video to user {user_id}...")
            await self._send_video(user_id, video_path, video_info)
            print(f"✅ Video sent successfully!")

            processing_time = time.time() - start_time

            return {
                'success': True,
                'error': None,
                'processing_time': processing_time,
                'video_size': file_size
            }

        except VideoDownloaderError as e:
            return {
                'success': False,
                'error': str(e),
                'processing_time': time.time() - start_time,
                'video_size': 0
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Unexpected error: {str(e)}",
                'processing_time': time.time() - start_time,
                'video_size': 0
            }
        finally:
            # 5. ВСЕГДА удаляем временный файл
            if video_path and os.path.exists(video_path):
                try:
                    os.remove(video_path)
                    print(f"✅ Временный файл удалён: {video_path}")
                except Exception as e:
                    print(f"⚠️ Ошибка при удалении файла: {e}")

    async def _get_video_info(self, url: str) -> Dict:
        """Определяет платформу и получает информацию о видео"""

        # Проверяем TikTok
        if self.tiktok_downloader.validate_url(url):
            print("📱 Обнаружен TikTok")
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                self.tiktok_downloader.get_video_url,
                url
            )

        # Проверяем Instagram
        elif self.instagram_downloader.validate_url(url):
            print("📸 Обнаружен Instagram")
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                self.instagram_downloader.get_video_url,
                url
            )

        else:
            raise ValueError("❌ Неподдерживаемая платформа. Отправь ссылку на TikTok или Instagram.")

    async def _download_video(self, video_url: str) -> str:
        """Скачивает видео во временный файл"""

        # Создаём временный файл
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            video_path = tmp_file.name

        print(f"⬇️ Скачивание видео: {video_url}")
        print(f"📁 Временный путь: {video_path}")

        # Скачиваем в отдельном потоке
        loop = asyncio.get_event_loop()

        # Определяем какой парсер использовать
        if 'tiktok' in video_url.lower() or 'vm.tiktok' in video_url:
            downloader = self.tiktok_downloader
        else:
            downloader = self.instagram_downloader

        success = await loop.run_in_executor(
            None,
            downloader.download_video,
            video_url,
            video_path
        )

        if not success:
            raise VideoDownloaderError("Не удалось скачать видео")

        print(f"✅ Видео скачано: {video_path}")
        return video_path

    async def _send_video(self, user_id: int, video_path: str, video_info: Dict):
        """Отправляет видео как видео (не как файл)"""

        # Формируем подпись
        caption = f"🎬 {video_info.get('title', 'Video')}\n"
        if video_info.get('author'):
            caption += f"👤 Автор: {video_info['author']}\n"
        if video_info.get('description'):
            caption += f"📝 {video_info['description'][:100]}"

        # Отправляем как видео (используется InputFile с retry)
        video = InputFile(video_path)

        await safe_send_video(
            bot=self.bot,
            chat_id=user_id,
            video=video,
            caption=caption[:1024],  # Лимит Telegram
            width=720,
            height=1280,
            supports_streaming=True
        )

        print(f"✅ Видео отправлено пользователю {user_id}")
