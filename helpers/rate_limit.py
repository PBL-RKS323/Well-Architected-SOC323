"""Rate limit per IP sederhana di memori proses.

Cocok untuk satu proses PBL. Bila aplikasi memakai banyak worker, state ini tidak
dibagi antarproses sehingga batas efektif berlipat; gunakan Redis atau reverse
proxy untuk deployment multi-worker.
"""
import threading
import time

from flask import current_app, request

_lock = threading.Lock()
_LIMITS = {
    "login": "RATE_LIMIT_LOGIN_MAX_FAILURES",
    "register": "RATE_LIMIT_REGISTER_MAX",
    "reset": "RATE_LIMIT_RESET_MAX",
}


def _bucket(action):
    store = current_app.extensions.setdefault("rate_limit_store", {})
    key = (action, request.remote_addr or "unknown")
    return store.setdefault(key, {"attempts": [], "blocked_until": 0.0, "strikes": 0})


def cek_rate_limit(action):
    """Kembalikan sisa detik blokir, atau 0 bila boleh lanjut."""
    now = time.time()
    with _lock:
        bucket = _bucket(action)
        if bucket["blocked_until"] > now:
            return max(1, int(bucket["blocked_until"] - now + 0.999))
        return 0


def catat_rate_limit(action):
    now = time.time()
    window = int(current_app.config.get("RATE_LIMIT_WINDOW_SECONDS", 900))
    limit = int(current_app.config.get(_LIMITS[action], 10))
    base = int(current_app.config.get("RATE_LIMIT_BASE_DELAY_SECONDS", 60))
    with _lock:
        bucket = _bucket(action)
        bucket["attempts"] = [t for t in bucket["attempts"] if now - t < window]
        bucket["attempts"].append(now)
        if len(bucket["attempts"]) >= limit:
            delay = min(3600, base * (2 ** bucket["strikes"]))
            bucket["blocked_until"] = now + delay
            bucket["strikes"] += 1
            bucket["attempts"] = []
            return delay
    return 0


def reset_rate_limit(action):
    with _lock:
        store = current_app.extensions.setdefault("rate_limit_store", {})
        store.pop((action, request.remote_addr or "unknown"), None)
