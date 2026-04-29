"""Carga la configuración definida en Estructura.py y la URL a scrapear."""
from Estructura import (
    claveshtml,
    nombrebd,
    columnasbd,
    DATABASE_URL,
    REQUEST_TIMEOUT_SECONDS,
    RETRY_ATTEMPTS,
    LOG_LEVEL,
)

BASE_URL = "https://itch.io/games/tag-roguelike"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0 Safari/537.36"
)

HTML_TO_COLUMN = dict(zip(claveshtml, columnasbd))

__all__ = [
    "claveshtml",
    "nombrebd",
    "columnasbd",
    "DATABASE_URL",
    "REQUEST_TIMEOUT_SECONDS",
    "RETRY_ATTEMPTS",
    "LOG_LEVEL",
    "BASE_URL",
    "USER_AGENT",
    "HTML_TO_COLUMN",
]
