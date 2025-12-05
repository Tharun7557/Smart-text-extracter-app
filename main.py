# app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import os

# import config to set Tesseract path on Windows early
from . import config  # noqa: F401
from .routes import router

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(title="Smart Text Extractor", version="2.0")

app.include_router(router, prefix="/api", tags=["extractor"])

# serve static files
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

@app.get("/", response_class=HTMLResponse)
async def index():
    html_file = os.path.join(BASE_DIR, "templates", "index.html")
    with open(html_file, "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())
