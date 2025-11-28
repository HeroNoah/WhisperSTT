import subprocess
import os
import sys

print(f"Python executable: {sys.executable}")
print(f"PATH: {os.environ.get('PATH')}")

try:
    # Try to run ffmpeg directly
    result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
    print("ffmpeg found via subprocess!")
    print(result.stdout.split('\n')[0])
except FileNotFoundError:
    print("ffmpeg NOT found via subprocess (FileNotFoundError)")
except Exception as e:
    print(f"Error running ffmpeg: {e}")

try:
    # Check if we can find it with shutil.which
    import shutil
    ffmpeg_path = shutil.which('ffmpeg')
    print(f"shutil.which('ffmpeg'): {ffmpeg_path}")
except Exception as e:
    print(f"Error checking shutil.which: {e}")
