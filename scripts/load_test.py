import argparse
import asyncio
import json
import time

import httpx

DEFAULT_IMAGE_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGMAAQAABQABDQottAAAAABJRU5ErkJggg=="
)


def build_payload(endpoint):
    if endpoint == "/nlp/predict":
        return {"text": "I love fast inference!"}
    if endpoint == "/vision/predict":
        return {"image_base64": DEFAULT_IMAGE_BASE64}
    if endpoint == "/reco/recommend":
        return {"user_id": "load-test", "history": ["item-1"], "limit": 5}
    raise ValueError("Unsupported endpoint")


async def worker(client, url, endpoint, headers, count):
    payload = build_payload(endpoint)
    for _ in range(count):
        await client.post(f"{url}{endpoint}", headers=headers, json=payload)


async def run_load(base_url, endpoint, api_key, total, concurrency):
    headers = {"X-API-Key": api_key}
    per_worker = max(1, total // concurrency)
    async with httpx.AsyncClient(timeout=10.0) as client:
        tasks = [worker(client, base_url, endpoint, headers, per_worker) for _ in range(concurrency)]
        start = time.time()
        await asyncio.gather(*tasks)
        elapsed = time.time() - start
    print(json.dumps({"total_requests": per_worker * concurrency, "seconds": round(elapsed, 2)}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8080")
    parser.add_argument("--endpoint", default="/nlp/predict")
    parser.add_argument("--api-key", default="devkey")
    parser.add_argument("--total", type=int, default=200)
    parser.add_argument("--concurrency", type=int, default=10)
    args = parser.parse_args()

    asyncio.run(run_load(args.base_url, args.endpoint, args.api_key, args.total, args.concurrency))


if __name__ == "__main__":
    main()
