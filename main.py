"""
Telegram бот для скачивания видео из TikTok и Instagram
"""
import sys
import io
# Исправляем кодировку для Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
import asyncio
import os
from dotenv import load_dotenv
from database import (
    init_db, save_user,
    set_admin, is_admin,
    add_channel, save_download, get_user_downloads,
    get_download_stats, get_platform_stats, get_active_plans,
    get_plan, get_active_channels
)
from services.subscription import SubscriptionChecker
from services.video_processor import VideoProcessor
from keyboards.download_keys import (
    get_subscription_keyboard,
    get_payment_options_keyboard,
    get_stars_plans_keyboard
)
from payments import create_stars_invoice
from utils.retry_helpers import safe_send_message, safe_send_video

# Загружаем переменные из .env
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

# Каналы для проверки подписки (через запятую в .env)
SUBSCRIPTION_CHANNELS = os.getenv("SUBSCRIPTION_CHANNELS", "").split(",") if os.getenv("SUBSCRIPTION_CHANNELS") else []

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

# ==================== ИНИЦИАЛИЗАЦИЯ ====================

init_db()

# ==================== МАШИНА СОСТОЯНИЙ (FSM) ====================

class DownloadForm(StatesGroup):
    """Состояния для скачивания видео"""
    waiting_for_url = State()           # Ожидание ссылки
    choosing_payment_method = State()   # Выбор способа оплаты
    waiting_for_subscription = State()  # Ожидание подписки
    choosing_stars_plan = State()       # Выбор тарифа Stars

# ==================== КЛАВИАТУРЫ ====================

cancel_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="❌ Отмена")]],
    resize_keyboard=True
)

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎬 Скачать видео"), KeyboardButton(text="📜 Моя история")],
        [KeyboardButton(text="ℹ️ Как пользоваться"), KeyboardButton(text="⭐ Купить подписку")]
    ],
    resize_keyboard=True
)

admin_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📊 Статистика")],
        [KeyboardButton(text="⬅️ В меню")]
    ],
    resize_keyboard=True
)


# ==================== ХЕНДЛЕРЫ КОМАНД ====================

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Приветствие"""
    user_id = message.from_user.id

    # Сохраняем пользователя
    save_user(
        user_id=user_id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )

    # Если админ указан - делаем его админом
    if ADMIN_ID and user_id == ADMIN_ID:
        set_admin(user_id)

    if len(SUBSCRIPTION_CHANNELS) > 0:
        # Если каналы настроены, проверяем подписку
        from services.subscription import SubscriptionChecker
        checker = SubscriptionChecker(bot)
        is_subscribed, _ = await checker.check_user_subscription(user_id, SUBSCRIPTION_CHANNELS)

        if not is_subscribed:
            await message.answer(
                "🔒 <b>Добро пожаловать!</b>\n\n"
                "Для использования бота необходимо подписаться на каналы:\n\n"
                f"📢 {', '.join(SUBSCRIPTION_CHANNELS)}\n\n"
                "Выбери действие в меню:",
                reply_markup=main_keyboard
            )
        else:
            await message.answer(
                "<b>Добро пожаловать! 🎉</b>\n\n"
                "Я бот для скачивания видео из TikTok и Instagram.\n\n"
                "🎬 <b>Скачать видео</b> — отправь ссылку\n"
                "📜 <b>История</b> — твои скачивания\n"
                "⭐ <b>Купить подписку</b> — оплата через Stars\n\n"
                "Выбери действие в меню:",
                reply_markup=main_keyboard
            )
    else:
        # Если каналы не настроены
        await message.answer(
            "<b>Добро пожаловать! 🎉</b>\n\n"
            "Я бот для скачивания видео из TikTok и Instagram.\n\n"
            "🎬 <b>Скачать видео</b> — отправь ссылку\n"
            "📜 <b>История</b> — твои скачивания\n"
            "⭐ <b>Купить подписку</b> — оплата через Stars\n\n"
            "Выбери действие в меню:",
            reply_markup=main_keyboard
        )


@dp.message(Command("admin"))
async def cmd_admin(message: types.Message):
    """Админ-панель"""
    user_id = message.from_user.id

    if not is_admin(user_id):
        await message.answer("❌ У тебя нет прав администратора")
        return

    await message.answer(
        "<b>🔧 Админ-панель</b>\n\n"
        "Выберите действие:",
        reply_markup=admin_keyboard
    )


@dp.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext):
    """Отмена текущего действия"""
    await state.clear()
    await message.answer(
        "❌ <b>Действие отменено</b>\n\n"
        "Мы вернулись в главное меню.",
        reply_markup=main_keyboard
    )


# ==================== СКАЧИВАНИЕ ВИДЕО ====================

@dp.message(F.text == "🎬 Скачать видео")
async def cmd_download_video(message: types.Message, state: FSMContext):
    """Начало процесса скачивания"""
    user_id = message.from_user.id

    # Проверяем подписку
    checker = SubscriptionChecker(bot)
    is_subscribed, unsubscribed = await checker.check_user_subscription(user_id, SUBSCRIPTION_CHANNELS)

    if is_subscribed or len(SUBSCRIPTION_CHANNELS) == 0:
        # Если подписан или каналы не настроены — сразу просим ссылку
        await message.answer(
            "✅ <b>Доступ разрешён!</b>\n\n"
            "🔗 Отправь ссылку на видео из TikTok или Instagram:",
            reply_markup=cancel_keyboard
        )
        await state.set_state(DownloadForm.waiting_for_url)
    else:
        # Если не подписан — предлагаем варианты
        await message.answer(
            "🔒 <b>Требуется подписка</b>\n\n"
            "Для скачивания видео нужно:\n"
            "• Подписаться на каналы (бесплатно)\n"
            "• ИЛИ оплатить через Stars\n\n"
            "Выбери способ:",
            reply_markup=get_payment_options_keyboard()
        )
        await state.set_state(DownloadForm.choosing_payment_method)


@dp.callback_query(StateFilter(DownloadForm.choosing_payment_method), F.data == "pay:subscription")
async def pay_subscription(call: types.CallbackQuery, state: FSMContext):
    """Выбор подписки на каналы"""
    if len(SUBSCRIPTION_CHANNELS) == 0:
        await call.answer("❌ Каналы не настроены", show_alert=True)
        return

    await call.message.edit_text(
        "📢 <b>Подпишись на каналы:</b>\n\n"
        "После подписки нажми «✅ Я подписался»",
        reply_markup=get_subscription_keyboard(SUBSCRIPTION_CHANNELS)
    )
    await state.set_state(DownloadForm.waiting_for_subscription)
    await call.answer()


@dp.callback_query(StateFilter(DownloadForm.choosing_payment_method), F.data == "pay:stars")
async def pay_stars(call: types.CallbackQuery, state: FSMContext):
    """Выбор оплаты через Stars"""
    plans = get_active_plans()

    if not plans:
        await call.answer("❌ Тарифы не настроены", show_alert=True)
        return

    await call.message.edit_text(
        "⭐ <b>Выбери тариф:</b>\n\n"
        "После оплаты ты сможешь скачивать видео:",
        reply_markup=get_stars_plans_keyboard()
    )
    await state.set_state(DownloadForm.choosing_stars_plan)
    await call.answer()


@dp.callback_query(StateFilter(DownloadForm.choosing_stars_plan), F.data.startswith("plan:"))
async def select_stars_plan(call: types.CallbackQuery, state: FSMContext):
    """Выбран тариф Stars"""
    plan_id = int(call.data.split(":")[1])
    plan = get_plan(plan_id)

    if not plan:
        await call.answer("❌ Тариф не найден", show_alert=True)
        return

    # Создаём инвойс на оплату
    success = await create_stars_invoice(
        bot=bot,
        user_id=call.from_user.id,
        product_name=plan.name,
        description=f"Доступ к скачиванию видео\n\n{plan.description or ''}\nЛимит: {plan.downloads_limit or 'Безлимит'}",
        amount=plan.stars_price,
        payload=f"plan_{plan.id}_{call.from_user.id}"
    )

    if success:
        await state.clear()
        await call.answer()
    else:
        await call.answer("❌ Ошибка создания оплаты", show_alert=True)


@dp.callback_query(StateFilter(DownloadForm.choosing_payment_method), F.data == "pay:cancel")
async def pay_cancel(call: types.CallbackQuery, state: FSMContext):
    """Отмена скачивания"""
    await state.clear()
    await call.message.edit_text("❌ <b>Отменено</b>")
    await call.answer("Отменено")


@dp.callback_query(StateFilter(DownloadForm.waiting_for_subscription), F.data == "check_sub")
async def check_subscription_callback(call: types.CallbackQuery, state: FSMContext):
    """Проверка подписки после подписки"""
    user_id = call.from_user.id

    checker = SubscriptionChecker(bot)
    is_subscribed, unsubscribed = await checker.check_user_subscription(user_id, SUBSCRIPTION_CHANNELS)

    if is_subscribed:
        await call.message.edit_text(
            "✅ <b>Подписка подтверждена!</b>\n\n"
            "🔗 Теперь отправь ссылку на видео:"
        )
        await state.set_state(DownloadForm.waiting_for_url)
        await call.answer("Подписка подтверждена!")
    else:
        await call.answer(
            f"❌ Ты не подписался на: {', '.join(unsubscribed)}",
            show_alert=True
        )


@dp.message(DownloadForm.waiting_for_url)
async def process_video_url(message: types.Message, state: FSMContext):
    """Обработка ссылки на видео"""
    print("=" * 60)
    print("🎬 process_video_url CALLED!")
    print(f"📩 Message: {message.text[:50]}...")
    print("=" * 60)

    url = message.text.strip()
    user_id = message.from_user.id

    # Проверка формата
    from utils.validators import detect_platform
    platform = detect_platform(url)
    print(f"🔍 Detected platform: {platform}")

    if not platform:
        await safe_send_message(
            message.answer,
            "❌ <b>Неверная ссылка!</b>\n\n"
            "Отправь ссылку на видео из:\n"
            "• TikTok\n"
            "• Instagram\n\n"
            "Пример:\n"
            "https://www.tiktok.com/@user/video/123",
            reply_markup=cancel_keyboard
        )
        return

    # Отправляем сообщение о начале обработки
    processing_msg = await safe_send_message(
        message.answer,
        f"⏳ <b>Скачивание видео...</b>\n\n"
        f"📱 Платформа: {platform.capitalize()}\n"
        f"⏳ Пожалуйста, подождите..."
    )

    # Обрабатываем видео
    api_key = os.getenv('RAPIDAPI_KEY')
    processor = VideoProcessor(bot, use_api=True, api_key=api_key)
    result = await processor.process_video(
        user_id=user_id,
        url=url
    )

    # Сохраняем в статистику
    save_download(
        user_id=user_id,
        platform=platform,
        video_url=url,
        success=result['success'],
        error_message=result['error'],
        processing_time=result['processing_time'],
        video_size=result['video_size']
    )

    # Удаляем сообщение о обработке
    try:
        await processing_msg.delete()
    except Exception:
        pass

    # Отправляем результат
    if result['success']:
        await safe_send_message(
            message.answer,
            "✅ <b>Готово!</b>\n\n"
            f"⏱ Время обработки: {result['processing_time']:.2f} сек\n"
            f"📦 Размер: {result['video_size'] / 1024 / 1024:.2f} МБ\n\n"
            "🎬 Отправь ещё одну ссылку или нажми «❌ Отмена»",
            reply_markup=cancel_keyboard
        )
    else:
        await safe_send_message(
            message.answer,
            f"❌ <b>Ошибка!</b>\n\n"
            f"{result['error']}\n\n"
            f"Попробуй другую ссылку или обратись к администратору.",
            reply_markup=cancel_keyboard
        )


@dp.message(F.text == "📜 Моя история")
async def cmd_my_history(message: types.Message):
    """Показать историю скачиваний пользователя"""
    user_id = message.from_user.id
    downloads = get_user_downloads(user_id, limit=10)

    if not downloads:
        await message.answer(
            "📜 <b>Твоя история пуста</b>\n\n"
            "Ещё нет скачиваний. Нажми «🎬 Скачать видео» для начала!",
            reply_markup=main_keyboard
        )
        return

    text = "<b>📜 Последние скачивания:</b>\n\n"

    for i, download in enumerate(downloads, 1):
        platform_emoji = "📱" if download.platform == 'tiktok' else "📸"
        status_emoji = "✅" if download.success else "❌"

        text += f"{i}. {platform_emoji} {download.platform.capitalize()} {status_emoji}\n"
        text += f"   📅 {download.created_at.strftime('%d.%m.%Y %H:%M')}\n"

        if download.success:
            if download.video_size:
                size_mb = download.video_size / 1024 / 1024
                text += f"   📦 {size_mb:.2f} МБ\n"
            if download.processing_time:
                text += f"   ⏱ {download.processing_time:.2f} сек\n"
        else:
            if download.error_message:
                text += f"   ⚠️ {download.error_message[:50]}\n"

        text += "\n"

    await message.answer(text, reply_markup=main_keyboard)


@dp.message(F.text == "⭐ Купить подписку")
async def cmd_buy_subscription(message: types.Message):
    """Показать тарифы для покупки"""
    plans = get_active_plans()

    if not plans:
        await message.answer(
            "❌ <b>Тарифы не настроены</b>\n\n"
            "Обратитесь к администратору.",
            reply_markup=main_keyboard
        )
        return

    text = "⭐ <b>Тарифы для доступа:</b>\n\n"

    for plan in plans:
        text += f"💎 <b>{plan.name}</b> — {plan.stars_price}⭐\n"
        if plan.description:
            text += f"   {plan.description}\n"
        if plan.downloads_limit:
            text += f"   Лимит: {plan.downloads_limit} скачиваний\n"
        if plan.duration_hours:
            days = plan.duration_hours // 24
            text += f"   Срок: {days} дн.\n"
        text += "\n"

    await message.answer(
        text,
        reply_markup=get_stars_plans_keyboard()
    )


@dp.message(F.text == "ℹ️ Как пользоваться")
async def cmd_how_to_use(message: types.Message):
    """Инструкция по использованию"""
    await message.answer(
        "ℹ️ <b>Как пользоваться ботом</b>\n\n"
        "📹 <b>Поддерживаемые платформы:</b>\n"
        "• TikTok (vm.tiktok.com, tiktok.com)\n"
        "• Instagram (Reels, посты с видео)\n\n"
        "📝 <b>Инструкция:</b>\n"
        "1. Нажми «🎬 Скачать видео»\n"
        "2. Подпишись на каналы ИЛИ оплати Stars\n"
        "3. Отправь ссылку на видео\n"
        "4. Получи видео!\n\n"
        "⚠️ <b>Важно:</b>\n"
        "• Видео отправляется как видео, не как файл\n"
        "• Временные файлы удаляются сразу после отправки\n"
        "• Лимита на размер видео нет",
        reply_markup=main_keyboard
    )


@dp.message(F.text == "⬅️ В меню")
async def back_to_main_menu(message: types.Message):
    """Вернуться в главное меню"""
    await message.answer(
        "<b>🏠 Главное меню</b>",
        reply_markup=main_keyboard
    )


# ==================== АДМИН-КОМАНДЫ ====================

@dp.message(Command("addchannel"))
async def cmd_add_channel(message: types.Message):
    """Добавить канал для проверки подписки"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет прав")
        return

    args = message.text.split(maxsplit=2)
    if len(args) < 3:
        await message.answer(
            "❌ Неверный формат. Используй:\n"
            "<code>/addchannel @channel Название</code>\n\n"
            "Пример:\n"
            "<code>/addchannel @mychannel Мой канал</code>"
        )
        return

    channel_id = args[1]
    title = args[2]

    success = add_channel(channel_id=channel_id, title=title)

    if success:
        await message.answer(
            f"✅ <b>Канал добавлен!</b>\n\n"
            f"📢 {title}\n"
            f"🔗 {channel_id}"
        )
    else:
        await message.answer("❌ Ошибка при добавлении канала")


@dp.message(F.text == "📊 Статистика")
async def admin_stats(message: types.Message):
    """Статистика для админа"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Нет прав")
        return

    # Статистика скачиваний
    download_stats = get_download_stats(days=7)
    platform_stats = get_platform_stats()

    text = "<b>📊 Статистика бота:</b>\n\n"

    text += "<b>🎬 Скачивания (7 дней):</b>\n"
    text += f"📹 Всего: <b>{download_stats['total']}</b>\n"
    text += f"✅ Успешных: <b>{download_stats['successful']}</b>\n"
    text += f"❌ Ошибок: <b>{download_stats['failed']}</b>\n"
    text += f"📱 TikTok: <b>{download_stats['tiktok']}</b>\n"
    text += f"📸 Instagram: <b>{download_stats['instagram']}</b>\n"
    text += f"💵 Звёзд: <b>{download_stats['stars_revenue']}⭐</b>\n"
    text += f"👤 Уникальных: <b>{download_stats['unique_users']}</b>\n\n"

    text += "<b>📊 Всего за всё время:</b>\n"
    text += f"📱 TikTok: <b>{platform_stats['tiktok']}</b>\n"
    text += f"📸 Instagram: <b>{platform_stats['instagram']}</b>\n"

    await message.answer(text, reply_markup=admin_keyboard)


# ==================== ОБРАБОТКА ОПЛАТЫ STARS ====================

@dp.pre_checkout_query(lambda q: True)
async def process_pre_checkout_query(pre_checkout_query):
    """Подтверждение платежа"""
    await pre_checkout_query.answer(ok=True)


@dp.message(F.content_type == "successful_payment")
async def process_successful_payment(message: types.Message):
    """Успешная оплата через Stars"""
    payment = message.successful_payment
    user_id = message.from_user.id
    amount = payment.total_amount // 100

    await message.answer(
        f"✅ <b>Оплата прошла успешно!</b>\n\n"
        f"💰 Сумма: {amount}⭐\n"
        f"🎉 Теперь ты можешь скачивать видео!\n\n"
        f"Нажми «🎬 Скачать видео» для начала.",
        reply_markup=main_keyboard
    )


# ==================== О БОТЕ ====================

@dp.message(F.text == "ℹ️ О боте")
async def cmd_about(message: types.Message):
    """О боте"""
    await message.answer(
        "<b>ℹ️ О боте</b>\n\n"
        "Версия: 6.0\n\n"
        "Функции:\n"
        "• 🎬 Скачивание видео из TikTok/Instagram\n"
        "• 📜 История скачиваний\n"
        "• ⭐ Подписка через Telegram Stars\n"
        "• 📊 Статистика для админа\n\n"
        "Автор: Твой друг 🤖",
        reply_markup=main_keyboard
    )


# ==================== ЗАПУСК БОТА ====================

async def main():
    print("🚀 Бот запущен...")
    print(f"📱 Ссылка: https://t.me/{(await bot.get_me()).username}")
    if SUBSCRIPTION_CHANNELS:
        print(f"📢 Каналы: {', '.join(SUBSCRIPTION_CHANNELS)}")
    if ADMIN_ID:
        print(f"🔧 Админ: {ADMIN_ID}")
    print("📊 База данных подключена")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⛔ Бот остановлен")
