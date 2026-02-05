"""
Скрипт для исправления network errors в main.py
"""
import re

# Читаем файл
with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Заменяем проблемные вызовы message.answer на safe_send_message
# в функции process_video_url (строки 349 и 357)

# Первая замена - после "# Отправляем результат"
old_pattern1 = r'''    # Отправляем результат
    if result\['success'\]:
        await message\.answer\('''
new_pattern1 = '''    # Отправляем результат
    if result['success']:
        await safe_send_message(
            message.answer,'''

content = re.sub(old_pattern1, new_pattern1, content)

# Вторая замена - в блоке else
old_pattern2 = r'''    else:
        await message\.answer\(
            f"❌ <b>Ошибка!</b>\\n\\n"
            f"\{result\['error'\]\}\\n\\n"
            f"Попробуй другую ссылку или обратитесь к администратору\.",
            reply_markup=cancel_keyboard
        \)'''
new_pattern2 = '''    else:
        await safe_send_message(
            message.answer,
            f"❌ <b>Ошибка!</b>\\n\\n"
            f"{result['error']}\\n\\n"
            f"Попробуй другую ссылку или обратитесь к администратору.",
            reply_markup=cancel_keyboard
        )'''

content = re.sub(old_pattern2, new_pattern2, content)

# Также заменяем delete с обработкой ошибок
old_delete = '    await processing_msg.delete()'
new_delete = '''    try:
        await processing_msg.delete()
    except Exception:
        pass'''

content = content.replace(old_delete, new_delete)

# Записываем обратно
with open('main.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed!")
