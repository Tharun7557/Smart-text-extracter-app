# app/docx_utils.py
import io
from docx import Document

def create_docx_bytes(text: str, title: str = "Extracted Text") -> bytes:
    doc = Document()
    doc.add_heading(title, level=1)
    # break into paragraphs
    for block in text.split("\n\n"):
        if not block.strip():
            continue
        for line in block.splitlines():
            doc.add_paragraph(line)
        doc.add_paragraph("")  # spacer
    stream = io.BytesIO()
    doc.save(stream)
    stream.seek(0)
    return stream.read()
