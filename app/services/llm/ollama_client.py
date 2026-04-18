import httpx
from app.core.config import settings


class OllamaClient:
    async def generate(self, prompt: str):

        async with httpx.AsyncClient(timeout=300) as client:
            res = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": settings.OLLAMA_TEXT_MODEL,
                    "prompt": prompt,
                    "stream": False,
                },
            )

        return res.json().get("response", "")


ollama_client = OllamaClient()