# app/translation_utils.py
from deep_translator import GoogleTranslator
from fastapi import HTTPException

def translate_text(text: str, target_lang: str) -> str:
    if not text:
        return ""
    try:
        return GoogleTranslator(target=target_lang).translate(text)
    except Exception as e:
        # Could be network/limit issue or unsupported code
        raise HTTPException(status_code=500, detail=f"Translation error: {e}")
