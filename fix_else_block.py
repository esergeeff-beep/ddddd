"""
Fix else block in main.py
"""
with open('main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and replace line 361 (index 360)
for i, line in enumerate(lines):
    if i == 360:  # Line 361
        if 'await message.answer(' in line:
            lines[i] = '        await safe_send_message(\n'
        elif 'await safe_send_message(' in line:
            break  # Already fixed

with open('main.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Else block fixed!")
