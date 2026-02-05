"""
Direct fix for main.py line 361
"""
import sys

# Read file
with open('main.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix line 361 (index 360) - add message.answer
if 'await safe_send_message(' in lines[360] and 'message.answer' not in lines[360]:
    # Line 361 needs fixing
    lines[360] = '        await safe_send_message(\n'
    # Insert message.answer after line 361
    lines.insert(361, '            message.answer,\n')

# Write back
with open('main.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed line 361!")
