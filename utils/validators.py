"""
Валидация URL
"""
import re


def validate_tiktok_url(url: str) -> bool:
    """Проверяет URL TikTok"""
    patterns = [
        r'https?://(www\.)?tiktok\.com/@.*',  # Более宽容ительный паттерн
        r'https?://(www\.)?tiktok\.com/t/.*',
        r'https?://vm\.tiktok\.com/.*',
        r'https?://vt\.tiktok\.com/.*'
    ]

    url = url.strip()
    return any(re.match(pattern, url) for pattern in patterns)


def validate_instagram_url(url: str) -> bool:
    """Проверяет URL Instagram"""
    patterns = [
        r'https?://(www\.)?instagram\.com/p/[\w-]+',
        r'https?://(www\.)?instagram\.com/reel/[\w-]+',
        r'https?://(www\.)?instagram\.com/tv/[\w-]+'
    ]

    url = url.strip()
    return any(re.match(pattern, url) for pattern in patterns)


def detect_platform(url: str) -> str:
    """
    Определяет платформу по URL

    Returns:
        'tiktok', 'instagram' или None
    """
    if validate_tiktok_url(url):
        return 'tiktok'
    elif validate_instagram_url(url):
        return 'instagram'
    return None
