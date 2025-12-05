# app/routes.py
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from .ocr_utils import ocr_bytes
from .translation_utils import translate_text
from .docx_utils import create_docx_bytes
import io

router = APIRouter()

@router.post("/extract")
async def extract_image(file: UploadFile = File(...), lang: str = Form("eng")):
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")
    text = ocr_bytes(content, lang=lang)
    return JSONResponse({"text": text})

@router.post("/translate")
async def translate_endpoint(text: str = Form(...), target_lang: str = Form(...)):
    if text is None:
        raise HTTPException(status_code=400, detail="No text provided")
    translated = translate_text(text, target_lang)
    return JSONResponse({"translated": translated})

@router.post("/download")
async def download_docx(text: str = Form(...), filename: str = Form("extracted.docx")):
    if not text:
        raise HTTPException(status_code=400, detail="No text to export")
    b = create_docx_bytes(text, title=filename.replace(".docx", ""))
    return StreamingResponse(io.BytesIO(b),
                             media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                             headers={"Content-Disposition": f"attachment; filename={filename}"})
