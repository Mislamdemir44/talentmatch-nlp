"""Verileri tek bir SQLite dosyasında saklar; ayrı bir veritabanı kurmak gerekmez."""
import json
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path


class SQLiteStore:
    COLLECTIONS = ("resumes", "jobs")

    def __init__(self, path: str | Path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock, self._db:
            for name in self.COLLECTIONS:
                self._db.execute(f"CREATE TABLE IF NOT EXISTS {name} (id TEXT PRIMARY KEY, created_at TEXT, body TEXT)")

    def add(self, collection: str, data: dict) -> dict:
        record = {**data, "id": uuid.uuid4().hex, "created_at": datetime.now(timezone.utc).isoformat(timespec="microseconds")}
        with self._lock, self._db:
            self._db.execute(f"INSERT INTO {self._table(collection)} VALUES (?, ?, ?)",
                             (record["id"], record["created_at"], json.dumps(record, ensure_ascii=False)))
        return record

    def all(self, collection: str) -> list[dict]:
        with self._lock:
            rows = self._db.execute(f"SELECT body FROM {self._table(collection)} ORDER BY created_at DESC").fetchall()
        return [json.loads(body) for (body,) in rows]

    def get(self, collection: str, record_id: str) -> dict | None:
        with self._lock:
            row = self._db.execute(f"SELECT body FROM {self._table(collection)} WHERE id = ?", (record_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def delete(self, collection: str, record_id: str) -> bool:
        with self._lock, self._db:
            return self._db.execute(f"DELETE FROM {self._table(collection)} WHERE id = ?", (record_id,)).rowcount > 0

    def close(self) -> None:
        self._db.close()

    def _table(self, collection: str) -> str:
        if collection not in self.COLLECTIONS:
            raise ValueError(collection)
        return collection
