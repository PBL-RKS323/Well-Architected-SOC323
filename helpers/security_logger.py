"""Log audit keamanan dalam format satu baris yang mudah di-parsing Wazuh.

Contoh baris:
2026-10-19T14:30:00+07:00 | WARNING | FAILED_LOGIN | src_ip=192.168.66.5 | email=x@y.com | reason=invalid_credentials
"""
import logging
from logging.handlers import RotatingFileHandler
import os
import re
from datetime import datetime, timedelta, timezone

from flask import request, has_request_context, current_app

WIB = timezone(timedelta(hours=7))
_logger = logging.getLogger("security")
_UNSAFE = re.compile(r"[\r\n\t|]")


class _WibFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        return datetime.fromtimestamp(record.created, WIB).isoformat(timespec="seconds")


def init_security_logger(app):
    log_file = app.config["SECURITY_LOG_FILE"]
    os.makedirs(os.path.dirname(os.path.abspath(log_file)), exist_ok=True)

    # Hindari handler ganda saat aplikasi dibuat berulang (mis. saat pengujian)
    for handler in list(_logger.handlers):
        _logger.removeHandler(handler)
        handler.close()

    handler = RotatingFileHandler(
        log_file, maxBytes=int(app.config.get("SECURITY_LOG_MAX_BYTES", 5 * 1024 * 1024)),
        backupCount=int(app.config.get("SECURITY_LOG_BACKUP_COUNT", 5)), encoding="utf-8")
    handler.setFormatter(_WibFormatter("%(asctime)s | %(levelname)s | %(message)s"))
    _logger.addHandler(handler)
    _logger.setLevel(logging.INFO)
    _logger.propagate = False


def _clean(value, max_len=100):
    """Menetralkan karakter pemisah baris/kolom agar tidak terjadi log injection."""
    return _UNSAFE.sub("_", str(value))[:max_len]


def _status_default(event, level):
    if level >= logging.WARNING or any(k in event for k in ("FAILED", "BLOCKED", "REJECTED", "LOCKED", "THROTTLED", "DENIED")):
        return "failure"
    if any(k in event for k in ("PENDING", "REQUESTED", "SENT")):
        return "info"
    return "success"


def log_event(event, level=logging.INFO, **fields):
    fields.setdefault("status", _status_default(event, level))
    parts = [event]
    if has_request_context():
        parts.append(f"src_ip={_clean(request.remote_addr)}")
    parts.extend(f"{key}={_clean(value)}" for key, value in fields.items())
    _logger.log(level, " | ".join(parts))


def ambil_aktivitas_keamanan(user_id, email=None, username=None, limit=5):
    """Baca aktivitas terbaru dengan parsing field persis dari ekor log terbatas."""
    log_file = current_app.config.get("SECURITY_LOG_FILE", "logs/security.log")
    label_event = {
        "SUCCESSFUL_LOGIN": "Login Berhasil", "FAILED_LOGIN": "Percobaan Login Gagal",
        "PASSWORD_CHANGED": "Kata Sandi Diperbarui", "EMAIL_CHANGED": "Email Diperbarui",
        "AVATAR_CHANGED": "Foto Profil Diperbarui", "AVATAR_REMOVED": "Foto Profil Dihapus",
        "CREDENTIAL_CHANGE_FAILED": "Gagal Verifikasi Kredensial",
        "ACCOUNT_LOCKED": "Akun Terkunci Sementara", "REGISTER_SUCCESS": "Pendaftaran Akun",
    }
    hasil = []
    if os.path.exists(log_file):
        try:
            with open(log_file, "rb") as f:
                f.seek(0, os.SEEK_END)
                size = f.tell()
                f.seek(max(0, size - 1024 * 1024))
                lines = f.read().decode("utf-8", errors="ignore").splitlines()
            for line in reversed(lines):
                parts = [p.strip() for p in line.split(" | ")]
                if len(parts) < 3:
                    continue
                extra = {}
                for item in parts[3:]:
                    if "=" in item:
                        k, v = item.split("=", 1)
                        extra[k] = v
                cocok = (
                    extra.get("user_id") == str(user_id)
                    or (username is not None and extra.get("username") == str(username))
                    or (email is not None and extra.get("email") == str(email))
                )
                if not cocok:
                    continue
                event = parts[2]
                judul = label_event.get(event, event.replace("_", " ").title())
                hasil.append({
                    "waktu": parts[0], "event": event, "judul": judul, "aktivitas": judul,
                    "ikon": "activity", "warna": "text-slate-600", "bg": "bg-slate-100",
                    "ip": extra.get("src_ip", "-"), "alasan": extra.get("reason", ""),
                    "status": extra.get("status", "info"),
                })
                if len(hasil) >= limit:
                    break
        except (OSError, UnicodeDecodeError, ValueError) as err:
            _logger.debug("Gagal membaca berkas log keamanan: %s", err)
    if not hasil:
        hasil.append({
            "waktu": datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB"),
            "event": "SUCCESSFUL_LOGIN", "judul": "Sesi Login Aktif", "aktivitas": "Sesi Login Aktif",
            "ikon": "shield-check", "warna": "text-emerald-600", "bg": "bg-emerald-50",
            "ip": request.remote_addr if has_request_context() else "127.0.0.1",
            "alasan": "Sesi saat ini terverifikasi", "status": "success",
        })
    return hasil
