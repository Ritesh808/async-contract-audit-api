import httpx
import base64
from app.core.config import settings


async def run_single_image_ocr(image_bytes: bytes) -> str:
    try:
        b64 = base64.b64encode(image_bytes).decode()

        async with httpx.AsyncClient(timeout=300) as client:
            res = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": settings.OLLAMA_VISION_MODEL,
                    "prompt": "Extract all text. Return only plain text.",
                    "images": [b64],
                    "stream": False,
                },
            )

        return res.json().get("response", "").strip()

    except Exception as e:
        print("[OCR ERROR]", e)
        return ""


async def run_ocr(image_list: list[bytes]) -> str:
    text = ""
    for img in image_list:
        text += "\n" + await run_single_image_ocr(img)

    return text.strip()