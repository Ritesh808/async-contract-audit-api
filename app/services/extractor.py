from pypdf import PdfReader
import fitz  # PyMuPDF
from typing import Dict, Union


def extract_text_from_pdf(file_bytes: bytes) -> str:
    try:
        reader = PdfReader(file_bytes)
    except Exception:
        return ""

    extracted = []
    for page in reader.pages:
        try:
            text = page.extract_text() or ""
            extracted.append(text)
        except:
            extracted.append("")

    return "\n".join(extracted).strip()


def is_scanned_pdf(text: str, byte_size: int) -> bool:
    return len(text.strip()) < 30 and byte_size > 100_000


def pdf_to_images(pdf_bytes: bytes):
    """Convert PDF pages to PNG byte arrays"""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    images = []

    for page in doc:
        pix = page.get_pixmap(dpi=200)
        images.append(pix.tobytes("png"))

    return images


async def extract_document(file_bytes: bytes, filename: str) -> Dict[str, Union[str, bytes]]:
    ext = filename.lower().split(".")[-1]

    if ext == "pdf":
        text = extract_text_from_pdf(file_bytes)

        if is_scanned_pdf(text, len(file_bytes)):
            return {
                "type": "scanned_pdf",
                "content": pdf_to_images(file_bytes)   # LIST OF IMAGES
            }

        return {"type": "text", "content": text}

    elif ext == "txt":
        return {"type": "text", "content": file_bytes.decode(errors="ignore")}

    else:
        raise ValueError(f"Unsupported file type: {ext}")