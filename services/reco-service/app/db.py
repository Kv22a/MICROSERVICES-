import os
import sqlite3
import threading
import time


class RecoDB:
    def __init__(self, path: str):
        self.path = path
        dir_path = os.path.dirname(path)
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.lock = threading.Lock()
        self._init_db()

    def _init_db(self):
        with self.lock:
            self.conn.execute(
                "CREATE TABLE IF NOT EXISTS user_history (user_id TEXT, item_id TEXT, ts INTEGER)"
            )
            self.conn.commit()

    def add_history(self, user_id: str, items):
        if not items:
            return
        ts = int(time.time())
        rows = [(user_id, item, ts) for item in items]
        with self.lock:
            self.conn.executemany(
                "INSERT INTO user_history (user_id, item_id, ts) VALUES (?, ?, ?)",
                rows,
            )
            self.conn.commit()

    def get_history(self, user_id: str):
        with self.lock:
            rows = self.conn.execute(
                "SELECT item_id FROM user_history WHERE user_id = ?",
                (user_id,),
            ).fetchall()
        return {row[0] for row in rows}
