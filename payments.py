"""
Модуль для работы с Telegram Stars (оплата)
"""

from aiogram import Bot, types


async def create_stars_invoice(
    bot: Bot,
    user_id: int,
    product_name: str,
    description: str,
    amount: int,  # в звёздах (целое число)
    payload: str  # данные для идентификации платежа
) -> bool:
    """
    Создаёт инвойс для оплаты через Telegram Stars

    Args:
        bot: Экземпляр бота
        user_id: ID пользователя
        product_name: Название товара
        description: Описание
        amount: Сумма в звёздах (целое число)
        payload: Уникальные данные платежа

    Returns:
        bool: Успешность отправки инвойса
    """
    try:
        await bot.send_invoice(
            chat_id=user_id,
            title=product_name,
            description=description,
            payload=payload,
            currency="XTR",  # Telegram Stars
            prices=[
                types.LabeledPrice(
                    label=product_name,
                    amount=amount  # в звёздах
                )
            ],
            provider_token="",  # Пустая строка для Stars
            start_parameter="stars_payment"
        )

        return True

    except Exception as e:
        print(f"❌ Ошибка при создании инвойса: {e}")
        return False
