import mongomock
import pytest

from src.database.mongodb_manager import MongoStore
from src.database.sqlite_store import SQLiteStore


@pytest.fixture(params=["sqlite", "mongo"])
def store(request, tmp_path):
    return SQLiteStore(tmp_path / "t.db") if request.param == "sqlite" else MongoStore(client=mongomock.MongoClient())


def test_add_list_get_delete(store):
    first = store.add("jobs", {"title": "İlk"})
    second = store.add("jobs", {"title": "İkinci"})
    assert [j["title"] for j in store.all("jobs")] == ["İkinci", "İlk"]
    assert store.get("jobs", first["id"]) == first
    assert store.delete("jobs", second["id"]) and not store.delete("jobs", second["id"])
    assert store.all("jobs") == [first]


def test_data_survives_restart(tmp_path):
    store = SQLiteStore(tmp_path / "t.db")
    job = store.add("jobs", {"title": "Kalıcı"})
    store.close()
    assert SQLiteStore(tmp_path / "t.db").all("jobs") == [job]


def test_same_clock_value_keeps_order(store, monkeypatch):
    from datetime import datetime, timezone
    from src.database import record

    class FrozenClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2020, 1, 1, tzinfo=timezone.utc)

    monkeypatch.setattr(record, "datetime", FrozenClock)
    for title in "abc":
        store.add("jobs", {"title": title})
    assert [j["title"] for j in store.all("jobs")] == ["c", "b", "a"]
