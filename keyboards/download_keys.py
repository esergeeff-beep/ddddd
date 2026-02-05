"""
Клавиатуры для модуля скачивания видео
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database import get_active_channels, get_active_plans


def get_subscription_keyboard(channel_ids: list):
    """Клавиатура с каналами для подписки"""
    buttons = []

    for channel_id in channel_ids:
        # Преобразуем channel_id в ссылку
        channel_link = channel_id
        if not channel_link.startswith('http'):
            if channel_link.startswith('@'):
                channel_link = channel_link
            else:
                channel_link = f"@{channel_link}"

        # Убираем @ для ссылки
        clean_link = channel_link.lstrip('@')

        buttons.append([
            InlineKeyboardButton(
                text=f"📢 {channel_id}",
                url=f"https://t.me/{clean_link}"
            )
        ])

    # Кнопка проверки
    buttons.append([
        InlineKeyboardButton(text="✅ Я подписался", callback_data="check_sub")
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_payment_options_keyboard():
    """Клавиатура выбора способа оплаты"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 Подписка на каналы (бесплатно)", callback_data="pay:subscription")],
            [InlineKeyboardButton(text="⭐ Оплатить Telegram Stars", callback_data="pay:stars")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="pay:cancel")]
        ]
    )


def get_stars_plans_keyboard():
    """Клавиатура с тарифами Stars"""
    plans = get_active_plans()
    buttons = []

    for plan in plans:
        price_text = f"{plan.name} — {plan.stars_price}⭐"
        buttons.append([
            InlineKeyboardButton(text=price_text, callback_data=f"plan:{plan.id}")
        ])

    # Кнопка "Назад"
    buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="pay:back")])

    return InlineKeyboardMarkup(inline_keyboard=buttons)
