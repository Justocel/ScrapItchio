"""Scraper de https://itch.io/games/tag-roguelike usando requests + BeautifulSoup."""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Iterator

import requests
from bs4 import BeautifulSoup, Tag

from config import (
    BASE_URL,
    REQUEST_TIMEOUT_SECONDS,
    RETRY_ATTEMPTS,
    USER_AGENT,
)

logger = logging.getLogger(__name__)


@dataclass
class JuegoScrapeado:
    genero: str | None
    titulo: str
    descripcion: str | None
    autor: str | None
    enlace: str | None


def _fetch(url: str, session: requests.Session) -> str | None:
    """GET con reintentos y backoff exponencial. Devuelve None si todos fallan."""
    for intento in range(1, RETRY_ATTEMPTS + 1):
        try:
            resp = session.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as exc:
            espera = 2 ** (intento - 1)
            logger.warning(
                "Intento %d/%d falló para %s: %s (reintento en %ds)",
                intento, RETRY_ATTEMPTS, url, exc, espera,
            )
            if intento < RETRY_ATTEMPTS:
                time.sleep(espera)
    logger.error("Se agotaron los reintentos para %s", url)
    return None


def _texto(tag: Tag | None) -> str | None:
    if tag is None:
        return None
    txt = tag.get_text(strip=True)
    return txt or None


def _parse_celda(cell: Tag) -> JuegoScrapeado | None:
    """Extrae los datos definidos en claveshtml desde un .game_cell."""
    title_link = cell.select_one("a.title.game_link")
    if title_link is None:
        return None
    titulo = _texto(title_link)
    if not titulo:
        return None

    enlace = title_link.get("href")
    if isinstance(enlace, list):
        enlace = enlace[0] if enlace else None

    return JuegoScrapeado(
        genero=_texto(cell.select_one(".game_genre")),
        titulo=titulo,
        descripcion=_texto(cell.select_one(".game_text")),
        autor=_texto(cell.select_one(".game_author")),
        enlace=enlace,
    )


def _parse_pagina(html: str) -> list[JuegoScrapeado]:
    soup = BeautifulSoup(html, "lxml")
    celdas = soup.select(".game_cell")
    juegos: list[JuegoScrapeado] = []
    for celda in celdas:
        juego = _parse_celda(celda)
        if juego is not None:
            juegos.append(juego)
    logger.info("Parseados %d juegos de %d celdas", len(juegos), len(celdas))
    return juegos


def scrape(max_paginas: int = 1, delay_segundos: float = 1.0) -> Iterator[JuegoScrapeado]:
    """Itera sobre los juegos scrapeados de las primeras `max_paginas` páginas."""
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"})

    for pagina in range(1, max_paginas + 1):
        url = BASE_URL if pagina == 1 else f"{BASE_URL}?page={pagina}"
        logger.info("Scrapeando página %d: %s", pagina, url)
        html = _fetch(url, session)
        if html is None:
            break

        juegos = _parse_pagina(html)
        if not juegos:
            logger.info("Sin resultados en página %d, finalizando.", pagina)
            break

        yield from juegos

        if pagina < max_paginas:
            time.sleep(delay_segundos)
