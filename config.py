# app/config.py
import platform
import os
import pytesseract

# If on Windows, try to select a reasonable default Tesseract path.
if platform.system() == "Windows":
    # Typical installation paths - update if yours is different.
    possible = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"
    ]
    for p in possible:
        if os.path.exists(p):
            pytesseract.pytesseract.tesseract_cmd = p
            break

# If user wants to override with an environment variable:
env_path = os.getenv("TESSERACT_CMD")
if env_path:
    pytesseract.pytesseract.tesseract_cmd = env_path
