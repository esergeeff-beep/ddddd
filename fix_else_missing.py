"""
Fix missing message.answer argument in else block
"""
with open('main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the else block - add missing message.answer
old = '''    else:
        await safe_send_message(
            f"❌ <b>Ошибка!</b>\\n\\n"
            f"{result['error']}\\n\\n"
            f"Попробуй другую ссылку или обратитесь к администратору.",
            reply_markup=cancel_keyboard
        )'''

new = '''    else:
        await safe_send_message(
            message.answer,
            f"❌ <b>Ошибка!</b>\\n\\n"
            f"{result['error']}\\n\\n"
            f"Попробуй другую ссылку или обратитесь к администратору.",
            reply_markup=cancel_keyboard
        )'''

content = content.replace(old, new)

with open('main.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed message.answer in else block!")
