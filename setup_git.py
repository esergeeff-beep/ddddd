"""
Скрипт для автоматической инициализации Git и подготовки к деплою на Timeweb
Запустите: python setup_git.py
"""
import subprocess
import os
import sys

def run_command(cmd, description):
    """Выполняет команду и выводит результат"""
    print(f"\n{'='*60}")
    print(f"🔄 {description}")
    print(f"📝 Команда: {cmd}")
    print(f"{'='*60}")

    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        if result.returncode == 0:
            print(f"✅ Успешно!")
            if result.stdout:
                print(f"📤 Вывод:\n{result.stdout}")
            return True
        else:
            print(f"❌ Ошибка!")
            if result.stderr:
                print(f"📤 Ошибка:\n{result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Исключение: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("🚀 ПОДГОТОВКА ПРОЕКТА К DEPLOY НА TIMEWEB")
    print("="*60)

    # Проверяем наличие .gitignore
    if not os.path.exists('.gitignore'):
        print("❌ .gitignore не найден!")
        return False

    print("\n✅ .gitignore найден - API ключи защищены!")

    # Инициализация Git
    if not run_command("git init", "Инициализация Git репозитория"):
        return False

    # Очистка индекса от проблемных файлов (nul, con, prn и т.д.)
    print("\n⚠️  Очистка от зарезервированных имён Windows...")
    run_command("git rm --cached -f nul 2>nul || true", "Удаление nul из индекса")
    run_command("git rm --cached -f con 2>nul || true", "Удаление con из индекса")
    run_command("git rm --cached -f prn 2>nul || true", "Удаление prn из индекса")

    # Добавление всех файлов
    if not run_command("git add .", "Добавление файлов в Git"):
        return False

    # Проверка статуса
    if not run_command("git status", "Проверка статуса Git"):
        return False

    # Коммит
    commit_msg = "Initial commit: Telegram bot for TikTok/Instagram video downloading"
    if not run_command(f'git commit -m "{commit_msg}"', "Создание коммита"):
        return False

    print("\n" + "="*60)
    print("✅ ПОДГОТОВКА ЗАВЕРШЕНА!")
    print("="*60)
    print("\n📋 СЛЕДУЮЩИЕ ШАГИ:")
    print("-" * 60)
    print("1️⃣  Создайте репозиторий на GitHub:")
    print("    • Зайдите на https://github.com")
    print("    • Нажмите 'New' → 'New repository'")
    print("    • Назовите 'telegram_bot'")
    print("    • ❌ НЕ ставьте галочку 'Add a README file'")
    print("    • Нажмите 'Create repository'")
    print()
    print("2️⃣  Свяжите локальный Git с GitHub:")
    print("    • Скопируйте HTTPS ссылку вашего репозитория")
    print("    • Выполните команду:")
    print("      git remote add origin <ВАША_SСЫЛКА>")
    print("      git push -u origin main")
    print()
    print("3️⃣  После пуша:")
    print("    • Откройте Timeweb")
    print("    • В разделе Deploy выберите 'Git'")
    print("    • Вставьте ссылку на GitHub репозиторий")
    print("    • Нажмите 'Deploy Project'")
    print()
    print("📖 Полная инструкция: TIMEWEB_DEPLOY.md")
    print("="*60 + "\n")

    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Прервано пользователем")
        sys.exit(1)
