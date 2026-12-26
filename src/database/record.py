"""Yeni kayda kimlik ve oluşturulma zamanı verir."""
import threading
import uuid
from datetime import datetime, timedelta, timezone

_lock = threading.Lock()
_last = datetime.min.replace(tzinfo=timezone.utc)


def new_record(data: dict) -> dict:
    # Windows saati arka arkaya aynı değeri döndürebilir; sıralama bozulmasın diye zaman hep ileri gider.
    global _last
    with _lock:
        _last = max(datetime.now(timezone.utc), _last + timedelta(microseconds=1))
        created_at = _last.isoformat(timespec="microseconds")
    return {**data, "id": uuid.uuid4().hex, "created_at": created_at}
