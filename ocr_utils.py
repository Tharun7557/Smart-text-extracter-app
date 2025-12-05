# app/ocr_utils.py
import io
from PIL import Image
import numpy as np
import cv2
import pytesseract
from fastapi import HTTPException

def read_image_bytes(file_bytes: bytes):
    try:
        pil = Image.open(io.BytesIO(file_bytes)).convert("RGB")
        arr = np.array(pil)
        # Convert RGB -> BGR for OpenCV
        return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image file: {e}")

def preprocess_for_ocr(bgr_img, do_grayscale=True, contrast=1.2, denoise_h=10):
    """Returns image (grayscale) prepared for tesseract."""
    img = bgr_img.copy()
    if do_grayscale:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Contrast/brightness adjustment
    gray = cv2.convertScaleAbs(gray, alpha=contrast, beta=0)

    # Denoise
    gray = cv2.fastNlMeansDenoising(gray, None, h=denoise_h, templateWindowSize=7, searchWindowSize=21)

    # Optional adaptive threshold to sharpen text
    try:
        th = cv2.adaptiveThreshold(gray, 255,
                                   cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 11, 2)
    except Exception:
        th = gray
    return th

def ocr_bytes(file_bytes: bytes, lang: str = "eng") -> str:
    img = read_image_bytes(file_bytes)
    proc = preprocess_for_ocr(img)
    try:
        pil = Image.fromarray(proc)
        text = pytesseract.image_to_string(pil, lang=lang)
    except pytesseract.pytesseract.TesseractNotFoundError:
        raise HTTPException(status_code=500, detail="Tesseract not found. Install Tesseract or set TESSERACT_CMD env var.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR failure: {e}")
    return text.strip()
