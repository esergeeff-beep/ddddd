"""
База данных для Telegram бота скачивания видео
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

# База данных
DATABASE_URL = "sqlite:///bot_database.db"

# Создаём движок (engine)
engine = create_engine(
    DATABASE_URL,
    echo=False
)

# Базовый класс для моделей
Base = declarative_base()

# Создаём сессию для работы с БД
SessionLocal = sessionmaker(bind=engine)


# ==================== МОДЕЛИ (ТАБЛИЦЫ) ====================

class User(Base):
    """Модель пользователя"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, unique=True, nullable=False)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    is_admin = Column(Integer, default=0)  # Админ или нет
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<User(user_id={self.user_id}, username={self.username})>"


class Channel(Base):
    """Каналы для проверки подписки"""
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(String, unique=True, nullable=False)  # @channelname или -100XXXXXXXX
    channel_title = Column(String, nullable=False)            # Название для отображения
    is_active = Column(Integer, default=1)                    # Активен ли канал
    priority = Column(Integer, default=0)                     # Приоритет (сортировка)
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Channel(id={self.id}, title={self.channel_title})>"


class DownloadHistory(Base):
    """История скачиваний видео"""
    __tablename__ = "downloads"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    platform = Column(String, nullable=False)        # 'tiktok' или 'instagram'
    video_url = Column(String, nullable=False)
    success = Column(Integer, default=1)             # 1 - успешно, 0 - ошибка
    error_message = Column(String, nullable=True)
    processing_time = Column(Float, nullable=True)   # Время обработки в секундах
    video_size = Column(Integer, nullable=True)      # Размер в байтах
    payment_method = Column(String, nullable=True)   # 'subscription' или 'stars'
    stars_amount = Column(Integer, nullable=True)    # Количество звёзд (если оплата Stars)
    created_at = Column(DateTime, default=datetime.now, index=True)

    def __repr__(self):
        return f"<Download(id={self.id}, platform={self.platform}, success={self.success})>"


class SubscriptionPlan(Base):
    """Тарифы для оплаты через Stars"""
    __tablename__ = "subscription_plans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)             # Например: "Разовая", "День", "Неделя"
    description = Column(Text, nullable=True)
    downloads_limit = Column(Integer, nullable=True)  # Лимит скачиваний (None = безлимит)
    duration_hours = Column(Integer, nullable=True)   # Длительность в часах (None = навсегда)
    stars_price = Column(Integer, nullable=False)     # Цена в звёздах
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<SubscriptionPlan(id={self.id}, name={self.name}, price={self.stars_price}⭐)>"


# ==================== ИНИЦИАЛИЗАЦИЯ ====================

def init_db():
    """Создаёт все таблицы и добавляет начальные данные"""
    print("📊 Создание базы данных...")
    Base.metadata.create_all(engine)
    print("✅ База данных создана!")

    # Добавляем тестовые тарифы, если их нет
    add_sample_plans()


def get_session():
    """Возвращает новую сессию для работы с БД"""
    return SessionLocal()


# ==================== ПОЛЬЗОВАТЕЛИ ====================

def save_user(user_id: int, username: str = None, first_name: str = None, last_name: str = None):
    """Сохраняет или обновляет пользователя"""
    session = get_session()
    try:
        user = session.query(User).filter(User.user_id == user_id).first()

        if user:
            user.username = username
            user.first_name = first_name
            user.last_name = last_name
        else:
            user = User(
                user_id=user_id,
                username=username,
                first_name=first_name,
                last_name=last_name
            )
            session.add(user)

        session.commit()
        return user
    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка при сохранении пользователя: {e}")
        return None
    finally:
        session.close()


def set_admin(user_id: int):
    """Делает пользователя админом"""
    session = get_session()
    try:
        user = session.query(User).filter(User.user_id == user_id).first()
        if user:
            user.is_admin = 1
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка: {e}")
        return False
    finally:
        session.close()


def is_admin(user_id: int) -> bool:
    """Проверяет, является ли пользователь админом"""
    session = get_session()
    try:
        user = session.query(User).filter(User.user_id == user_id).first()
        return user and user.is_admin == 1
    finally:
        session.close()


# ==================== КАНАЛЫ ====================

def add_channel(channel_id: str, title: str, priority: int = 0) -> bool:
    """Добавляет канал для проверки подписки"""
    session = get_session()
    try:
        channel = Channel(
            channel_id=channel_id,
            channel_title=title,
            priority=priority
        )
        session.add(channel)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка при добавлении канала: {e}")
        return False
    finally:
        session.close()


def get_active_channels() -> list:
    """Получает все активные каналы"""
    session = get_session()
    try:
        channels = session.query(Channel).filter(
            Channel.is_active == 1
        ).order_by(Channel.priority).all()
        return channels
    finally:
        session.close()


# ==================== ИСТОРИЯ СКАЧИВАНИЙ ====================

def save_download(
    user_id: int,
    platform: str,
    video_url: str,
    success: bool = True,
    error_message: str = None,
    processing_time: float = None,
    video_size: int = None,
    payment_method: str = None,
    stars_amount: int = None
) -> int:
    """Сохраняет запись о скачивании"""
    session = get_session()
    try:
        download = DownloadHistory(
            user_id=user_id,
            platform=platform,
            video_url=video_url,
            success=1 if success else 0,
            error_message=error_message,
            processing_time=processing_time,
            video_size=video_size,
            payment_method=payment_method,
            stars_amount=stars_amount
        )
        session.add(download)
        session.commit()
        session.refresh(download)
        return download.id
    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка при сохранении скачивания: {e}")
        return None
    finally:
        session.close()


def get_user_downloads(user_id: int, limit: int = 20) -> list:
    """Получает историю скачиваний пользователя"""
    session = get_session()
    try:
        downloads = session.query(DownloadHistory).filter(
            DownloadHistory.user_id == user_id
        ).order_by(DownloadHistory.created_at.desc()).limit(limit).all()
        return downloads
    finally:
        session.close()


# ==================== СТАТИСТИКА ====================

def get_download_stats(days: int = 7) -> dict:
    """Получает статистику скачиваний за последние N дней"""
    from datetime import timedelta
    session = get_session()
    try:
        since = datetime.now() - timedelta(days=days)

        downloads = session.query(DownloadHistory).filter(
            DownloadHistory.created_at >= since
        ).all()

        total = len(downloads)
        successful = len([d for d in downloads if d.success])
        failed = total - successful

        tiktok_downloads = len([d for d in downloads if d.platform == 'tiktok'])
        instagram_downloads = len([d for d in downloads if d.platform == 'instagram'])

        stars_revenue = sum([d.stars_amount or 0 for d in downloads])

        unique_users = len(set([d.user_id for d in downloads]))

        return {
            "period_days": days,
            "total": total,
            "successful": successful,
            "failed": failed,
            "tiktok": tiktok_downloads,
            "instagram": instagram_downloads,
            "stars_revenue": stars_revenue,
            "unique_users": unique_users
        }
    finally:
        session.close()


def get_platform_stats() -> dict:
    """Получает статистику по платформам"""
    session = get_session()
    try:
        tiktok = session.query(DownloadHistory).filter(
            DownloadHistory.platform == 'tiktok'
        ).count()

        instagram = session.query(DownloadHistory).filter(
            DownloadHistory.platform == 'instagram'
        ).count()

        return {
            "tiktok": tiktok,
            "instagram": instagram
        }
    finally:
        session.close()


# ==================== ТАРИФЫ ПОДПИСКИ ====================

def get_active_plans() -> list:
    """Получает активные тарифы"""
    session = get_session()
    try:
        plans = session.query(SubscriptionPlan).filter(
            SubscriptionPlan.is_active == 1
        ).all()
        return plans
    finally:
        session.close()


def get_plan(plan_id: int):
    """Получает тариф по ID"""
    session = get_session()
    try:
        plan = session.query(SubscriptionPlan).filter(
            SubscriptionPlan.id == plan_id
        ).first()
        return plan
    finally:
        session.close()


def add_sample_plans():
    """Добавляет тестовые тарифы при первой инициализации"""
    session = get_session()
    try:
        # Проверяем, есть ли уже тарифы
        existing = session.query(SubscriptionPlan).count()
        if existing > 0:
            print("📊 Тарифы уже есть в базе")
            return

        # Добавляем тарифы
        plans = [
            SubscriptionPlan(
                name="Разовая",
                description="Одно скачивание",
                downloads_limit=1,
                duration_hours=None,
                stars_price=10
            ),
            SubscriptionPlan(
                name="На день",
                description="Безлимит на 24 часа",
                downloads_limit=None,
                duration_hours=24,
                stars_price=49
            ),
            SubscriptionPlan(
                name="На неделю",
                description="Безлимит на 7 дней",
                downloads_limit=None,
                duration_hours=168,  # 7 дней = 168 часов
                stars_price=149
            )
        ]

        session.add_all(plans)
        session.commit()
        print(f"📊 Добавлено {len(plans)} тарифов в базу!")

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка при добавлении тарифов: {e}")
    finally:
        session.close()
