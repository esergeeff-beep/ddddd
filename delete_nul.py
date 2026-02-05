import os
import sys

# Try multiple methods to delete the 'nul' file
file_path = r'c:\Новая папка\telegram_bot\nul'

print(f"Attempting to delete: {file_path}")

# Method 1: Direct deletion
try:
    os.remove(file_path)
    print("✅ Deleted successfully with os.remove()")
    sys.exit(0)
except Exception as e:
    print(f"❌ Method 1 failed: {e}")

# Method 2: UNC path
try:
    unc_path = fr'\\?\{file_path}'
    os.remove(unc_path)
    print("✅ Deleted successfully with UNC path")
    sys.exit(0)
except Exception as e:
    print(f"❌ Method 2 failed: {e}")

# Method 3: Using subprocess
try:
    import subprocess
    result = subprocess.run(['cmd', '/c', 'del', '/F', f'\\\\?\\{file_path}'],
                          capture_output=True)
    if result.returncode == 0:
        print("✅ Deleted successfully with cmd /c del")
        sys.exit(0)
    else:
        print(f"❌ Method 3 failed: {result.stderr.decode()}")
except Exception as e:
    print(f"❌ Method 3 failed: {e}")

print("\n❌ All methods failed. Try deleting manually in File Explorer with Administrator privileges.")
sys.exit(1)
