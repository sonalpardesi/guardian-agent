import subprocess
from PIL import Image

def take_snapshot():
    """
    Takes a screenshot using the Mac screencapture command
    and returns the file path.
    """
    print("\n[SYSTEM] Capturing user screen for multimodal analysis...")
    file_path = "current_screen.png"

    subprocess.run(["screencapture", "-x", file_path])
    print("[SUCCESS] Screenshot sent to Gemini.")
    return file_path