# services/document_parser.py

import os
import fitz
import docx
import pandas as pd
from PIL import Image
import pytesseract
import io

# --- IMPORTANT ---
# If you installed Tesseract in a non-standard location on Windows, you might need to add this line:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def _perform_ocr(image_bytes: bytes) -> str:
    try:
        image = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        print(f"Warning: Skipping OCR for an image due to an error: {e}")
        return ""

def _parse_docx(file_path: str) -> list:
    doc = docx.Document(file_path)
    content = []
    for para in doc.paragraphs:
        if para.text.strip():
            content.append({"type": "paragraph", "content": para.text})
    for table in doc.tables:
        table_data = [[cell.text for cell in row.cells] for row in table.rows]
        df = pd.DataFrame(table_data)
        if not df.empty:
            # Use first row as header and convert to markdown
            content.append({"type": "table", "content": df.to_markdown(index=False, headers=df.iloc[0]).strip()})
    for rel in doc.part.rels.values():
        if "image" in rel.target_ref:
            image_bytes = rel.target_part.blob
            ocr_text = _perform_ocr(image_bytes)
            if ocr_text.strip():
                content.append({"type": "ocr_text", "content": ocr_text})
    return content

def _parse_pdf(file_path: str) -> list:
    doc = fitz.open(file_path)
    content = []
    for page in doc:
        text = page.get_text("text")
        if text.strip():
            content.append({"type": "paragraph", "content": text})
        tables = page.find_tables()
        for table in tables:
            df = table.to_pandas()
            if not df.empty:
                content.append({"type": "table", "content": df.to_markdown(index=False)})
        for img in page.get_images(full=True):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            ocr_text = _perform_ocr(image_bytes)
            if ocr_text.strip():
                content.append({"type": "ocr_text", "content": ocr_text})
    doc.close()
    return content

# --- THIS IS THE FUNCTION THAT NEEDS TO EXIST ---
def parse_document(file_path: str) -> list:
    _, ext = os.path.splitext(file_path)
    if ext.lower() == ".docx":
        return _parse_docx(file_path)
    elif ext.lower() == ".pdf":
        return _parse_pdf(file_path)
    else:
        print(f"Unsupported file type: {ext}")
        return []