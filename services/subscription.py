"""
Сервис проверки подписки на каналы
"""
from typing import List, Tuple
from aiogram import Bot


class SubscriptionChecker:
    """Проверка подписки пользователя на каналы"""

    def __init__(self, bot: Bot):
        self.bot = bot

    async def check_user_subscription(self, user_id: int, channel_ids: List[str]) -> Tuple[bool, List[str]]:
        """
        Проверяет подписку на все каналы

        Args:
            user_id: ID пользователя
            channel_ids: Список ID каналов для проверки

        Returns:
            tuple: (is_subscribed, list_of_unsubscribed_channels)
        """
        if not channel_ids:
            # Если каналы не указаны, считаем что подписан
            return True, []

        unsubscribed = []

        for channel_id in channel_ids:
            try:
                member = await self.bot.get_chat_member(
                    chat_id=channel_id,
                    user_id=user_id
                )

                status = member.status
                subscribed_statuses = ["member", "administrator", "creator"]

                if status not in subscribed_statuses:
                    # Получаем название канала
                    try:
                        chat = await self.bot.get_chat(channel_id)
                        unsubscribed.append(chat.title)
                    except:
                        unsubscribed.append(channel_id)

            except Exception as e:
                print(f"Ошибка проверки подписки на {channel_id}: {e}")
                unsubscribed.append(channel_id)

        is_subscribed = len(unsubscribed) == 0
        return is_subscribed, unsubscribed
