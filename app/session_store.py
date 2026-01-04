from typing import Dict
from threading import Lock

class SessionStore:
    def __init__(self):
        self._store: Dict[str, dict] = {}
        self._lock = Lock()

    def get(self, request_id: str) -> dict:
        with self._lock:
            return self._store.get(request_id, {})

    def set(self, request_id: str, state: dict):
        with self._lock:
            self._store[request_id] = state

    def clear(self, request_id: str):
        with self._lock:
            self._store.pop(request_id, None)


SESSION_STORE = SessionStore()
