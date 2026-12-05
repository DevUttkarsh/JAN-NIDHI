import math
import re

import httpx

from app.core.config import get_settings


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def tokenize(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-zA-Z0-9\u0900-\u097F]{2,}", text.lower())}


async def generate_embedding(text: str) -> list[float] | None:
    """Generate vector embedding via OpenAI-compatible API when configured."""
    settings = get_settings()
    if settings.AI_PROVIDER == "hosted_openai" and settings.OPENAI_API_KEY:
        url = f"{settings.OPENAI_BASE_URL.rstrip('/')}/embeddings"
        headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"}
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                url,
                headers=headers,
                json={"model": settings.OPENAI_EMBEDDING_MODEL, "input": text[:6000]},
            )
            if resp.status_code == 200:
                return resp.json()["data"][0]["embedding"]
    return None
