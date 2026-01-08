import base64
from io import BytesIO

import httpx
from PIL import Image


async def load_image_from_url(url: str) -> Image.Image:
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return Image.open(BytesIO(resp.content)).convert("RGB")


def load_image_from_base64(data: str) -> Image.Image:
    raw = base64.b64decode(data)
    return Image.open(BytesIO(raw)).convert("RGB")
