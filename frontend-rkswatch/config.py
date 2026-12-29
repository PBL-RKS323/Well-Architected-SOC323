import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "rkswatch-dev-secret-key-2026")
    DEBUG = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    SITE_NAME = "RKSWATCH"
    HOTLINE = "0800-1-RKSWATCH"
    SUPPORT_EMAIL = "admin@rkswatch.id"
