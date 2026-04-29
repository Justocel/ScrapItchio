"""Punto de entrada: scrapea itch.io/tag-roguelike y persiste en PostgreSQL."""
from __future__ import annotations

import argparse
import logging

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from config import LOG_LEVEL
from database import get_session, init_db
from models import Juego
from scraper import JuegoScrapeado, scrape


def _configurar_logging() -> None:
    logging.basicConfig(
        level=LOG_LEVEL,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def _upsert(juego: JuegoScrapeado) -> tuple[bool, bool]:
    """Inserta o actualiza el juego. Devuelve (insertado, actualizado)."""
    with get_session() as session:
        existente = session.scalar(
            select(Juego).where(Juego.titulo == juego.titulo, Juego.autor == juego.autor)
        )
        if existente is None:
            session.add(
                Juego(
                    genero=juego.genero,
                    titulo=juego.titulo,
                    descripcion=juego.descripcion,
                    autor=juego.autor,
                    enlace=juego.enlace,
                )
            )
            session.commit()
            return True, False

        cambios = False
        for campo in ("genero", "descripcion", "enlace"):
            nuevo = getattr(juego, campo)
            if nuevo and getattr(existente, campo) != nuevo:
                setattr(existente, campo, nuevo)
                cambios = True
        if cambios:
            session.commit()
        return False, cambios


def main() -> int:
    parser = argparse.ArgumentParser(description="Scraper de itch.io tag-roguelike")
    parser.add_argument("--paginas", type=int, default=3, help="Cantidad de páginas a scrapear")
    parser.add_argument("--delay", type=float, default=1.0, help="Segundos entre páginas")
    args = parser.parse_args()

    _configurar_logging()
    log = logging.getLogger("main")

    try:
        init_db()
    except SQLAlchemyError as exc:
        log.error("No se pudo inicializar la base: %s", exc)
        return 1

    insertados = actualizados = total = 0
    try:
        for juego in scrape(max_paginas=args.paginas, delay_segundos=args.delay):
            total += 1
            try:
                ins, upd = _upsert(juego)
            except SQLAlchemyError as exc:
                log.error("Error guardando %r: %s", juego.titulo, exc)
                continue
            insertados += int(ins)
            actualizados += int(upd)
    except KeyboardInterrupt:
        log.warning("Interrumpido por el usuario.")

    log.info(
        "Listo. Procesados=%d insertados=%d actualizados=%d",
        total, insertados, actualizados,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
