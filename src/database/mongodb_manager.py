"""SQLiteStore ile aynı işlevleri MongoDB üzerinde sunar. MONGODB_URI tanımlıysa kullanılır."""
import uuid
from datetime import datetime, timezone


class MongoStore:
    def __init__(self, uri: str | None = None, database: str = "talentmatch_nlp", client=None):
        if client is None:
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000)
            client.admin.command("ping")  # adres yanlışsa hemen anlaşılsın
        self._client = client
        self._db = client[database]

    def add(self, collection: str, data: dict) -> dict:
        record = {**data, "id": uuid.uuid4().hex, "created_at": datetime.now(timezone.utc).isoformat(timespec="microseconds")}
        self._db[collection].insert_one({**record, "_id": record["id"]})
        return record

    def all(self, collection: str) -> list[dict]:
        return list(self._db[collection].find({}, {"_id": 0}).sort("created_at", -1))

    def get(self, collection: str, record_id: str) -> dict | None:
        return self._db[collection].find_one({"_id": record_id}, {"_id": 0})

    def delete(self, collection: str, record_id: str) -> bool:
        return self._db[collection].delete_one({"_id": record_id}).deleted_count > 0

    def close(self) -> None:
        self._client.close()
