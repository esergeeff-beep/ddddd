# 🚀 БЫСТРЫЙ СТАРТ - Timeweb Deploy

## 📋 ПОДГОТОВКА (локально)

### 1. Автоматическая настройка Git
```bash
cd "c:\Новая папка\telegram_bot"
python setup_git.py
```

### 2. Создание GitHub репозитория
1. https://github.com → **"New"** → **"New repository"**
2. Название: `telegram_bot`
3. ❌ Без README
4. **"Create repository"**

### 3. Пуш в GitHub
```bash
git remote add origin <ВАША_SСЫЛКА_С_GITHUB>
git branch -M main
git push -u origin main
```

---

## 🌐 DEPLOY НА TIMEWEB

### 1. Регистрация
https://timeweb.com → **"Sign Up"**

### 2. Создание проекта
- **"Create new site"**
- Домен: `my-tikbot` (или свой вариант)

### 3. Deploy через Git
- Раздел **"Deploy"** → **"Git"**
- Вставить ссылку на GitHub
- **"Deploy Project"**

### 4. Environment Variables
В **"Settings"** → **"Environment"** добавить:

```
BOT_TOKEN=8434234613:AAFxiWIfQ8HBuP5hrlVsmYMtzTm-JRacYi8
ADMIN_ID=953196139
SUBSCRIPTION_CHANNELS=
RAPIDAPI_KEY=c6b8f56150msh505a11bad721780p118c25jsn210101014173
```

### 5. Установка зависимостей
В **"Console"**:
```bash
pip install -r requirements.txt
```

### 6. Запуск бота
```bash
python main.py
```

---

## ✅ ПРОВЕРКА

1. Откройте бота: [@SaveTT_inst_bot](https://t.me/SaveTT_inst_bot)
2. `/start`
3. **"🎬 Скачать видео"**
4. Отправьте ссылку на видео

🎉 **Если скачалось - всё работает!**

---

## 🔧 ПОЛЕЗНЫЕ КОМАНДЫ

### Проверка Python версии
```bash
python --version  # Должно быть 3.10+
```

### Обновление pip
```bash
pip install --upgrade pip
```

### Просмотр логов
```bash
# В Timeweb Console
tail -f logs/bot.log
```

### Перезапуск бота
```bash
# Найти процесс
ps aux | grep main.py

# Убить процесс
kill <PID>

# Запустить снова
python main.py
```

---

## 📁 ВАЖНЫЕ ФАЙЛЫ

| Файл | Назначение |
|------|------------|
| [`.gitignore`](.gitignore) | Защита секретов (API ключи не попадут в Git) |
| [`.env`](.env) | Секретные данные (НЕ коммитить в Git!) |
| [`.env.example`](.env.example) | Шаблон (без секретов) |
| [`setup_git.py`](setup_git.py) | Автоматическая настройка Git |
| [`requirements.txt`](requirements.txt) | Зависимости Python |
| [`TIMEWEB_DEPLOY.md`](TIMEWEB_DEPLOY.md) | Полная инструкция |

---

## 🚨 ЧАСТЫЕ ПРОБЛЕМЫ

### Ошибка: "Cannot connect to host api.telegram.org"
**Решение:** ✅ Используйте Timeweb (удаленный сервер)

### RapidAPI 404
**Решение:** Проверьте ключ в `.env` и лимиты на RapidAPI

### Бот не отвечает
**Решение:** Проверьте логи в Timeweb Console

---

## 📚 ПОДРОБНАЯ ДОКУМЕНТАЦИЯ

- [TIMEWEB_DEPLOY.md](TIMEWEB_DEPLOY.md) - Полная инструкция
- [RAPIDAPI_SETUP.md](RAPIDAPI_SETUP.md) - Настройка RapidAPI

---

**Готово к деплою!** 🚀
