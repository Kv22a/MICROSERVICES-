import httpx


async def forward_request(url: str, payload: dict, headers: dict) -> httpx.Response:
    async with httpx.AsyncClient(timeout=10.0) as client:
        return await client.post(url, json=payload, headers=headers)
