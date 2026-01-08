from collections import deque
import time
import threading


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.hits = {}
        self.lock = threading.Lock()

    def allow(self, key: str):
        now = time.monotonic()
        with self.lock:
            queue = self.hits.setdefault(key, deque())
            while queue and queue[0] <= now - self.window_seconds:
                queue.popleft()
            if len(queue) >= self.max_requests:
                retry_after = int(self.window_seconds - (now - queue[0])) if queue else self.window_seconds
                return False, max(retry_after, 1)
            queue.append(now)
            return True, 0
