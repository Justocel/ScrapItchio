#con la misma logica, quiero crear un csv con todos los juegos roguelike
import csv
import logging
import re
import argparse
from difflib import SequenceMatcher

from Estructura import claveshtml, columnasbd, LOG_LEVEL
from scraper import scrape

#la idea es que salga un output con el csv
#quiero agregar variables booleanas
#estas dependen de si aparece una palabra en la descripcion
nuevas = ['procedural','pixel art','dungeon','permadeath','deck builder','multiplayer','singleplayer','open world','side scroller','top down','isometric','turn based','real time','roguelite','roguelike','action','adventure','rpg','strategy','simulation','horror','sci-fi','fantasy','cyberpunk','steampunk','card','board game','platformer','metroidvania','soulslike','bullet hell','twin stick shooter','survival','crafting','farming','city builder','tycoon','sandbox','open world']
#es importante que el codigo tome bien estas variables aunque haya typos o palabras que se parecen pero no son iguales exactamente

# --- Fuzzy matching --------------------------------------------------------

_TOKEN_RE = re.compile(r"[a-záéíóúñü0-9]+", re.IGNORECASE)
_COMPACT_RE = re.compile(r"[^a-z0-9áéíóúñü]+")


def _normalizar(texto: str) -> str:
    return texto.lower().strip()


def _tokenizar(texto: str) -> list[str]:
    return _TOKEN_RE.findall(_normalizar(texto))


def _compactar(texto: str) -> str:
    """Deja solo alfanuméricos: 'pixel art' -> 'pixelart', 'sci-fi' -> 'scifi'."""
    return _COMPACT_RE.sub("", _normalizar(texto))


def keyword_presente(texto: str, keyword: str, umbral: float = 0.85) -> bool:
    """True si `keyword` aparece en `texto` aceptando typos y variaciones.

    Estrategia, en orden:
      1. Substring exacto (texto normalizado).
      2. Substring sobre texto compactado (sin espacios ni guiones), para
         capturar fusiones tipo 'pixelart' / 'turn-based' / 'deckbuilder'.
      3. Ratio fuzzy de cada token vs el keyword (1 palabra) o vs la
         versión compacta (multi-palabra fusionada en un token).
      4. Ratio fuzzy sobre ventana deslizante de N tokens.
    """
    if not texto or not keyword:
        return False

    t_norm = _normalizar(texto)
    kw_norm = _normalizar(keyword)
    if kw_norm in t_norm:
        return True

    kw_compact = _compactar(keyword)
    if kw_compact and kw_compact in _compactar(texto):
        return True

    tokens = _tokenizar(texto)
    if not tokens:
        return False

    kw_tokens = _TOKEN_RE.findall(kw_norm)
    n = len(kw_tokens)
    if n == 0:
        return False

    for tok in tokens:
        objetivo = kw_norm if n == 1 else kw_compact
        if SequenceMatcher(None, tok, objetivo).ratio() >= umbral:
            return True

    if n > 1:
        for i in range(len(tokens) - n + 1):
            ventana = " ".join(tokens[i : i + n])
            if SequenceMatcher(None, ventana, kw_norm).ratio() >= umbral:
                return True

    return False


# --- CSV -------------------------------------------------------------------

def _columna_boolean(keyword: str) -> str:
    return "kw_" + re.sub(r"[^a-z0-9]+", "_", keyword.lower()).strip("_")


def _fila(juego, keywords: list[str]) -> dict:
    descripcion = juego.descripcion or ""
    fila = {
        "genero": juego.genero or "",
        "titulo": juego.titulo,
        "descripcion": descripcion,
        "autor": juego.autor or "",
        "enlace": juego.enlace or "",
    }
    for kw in keywords:
        fila[_columna_boolean(kw)] = int(keyword_presente(descripcion, kw))
    return fila


def main() -> int:
    parser = argparse.ArgumentParser(description="Exporta los juegos a CSV con flags booleanos.")
    parser.add_argument("--paginas", type=int, default=3)
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--salida", default="roguelike.csv")
    parser.add_argument("--umbral", type=float, default=0.85, help="Umbral de similitud (0-1)")
    args = parser.parse_args()

    logging.basicConfig(
        level=LOG_LEVEL,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    log = logging.getLogger("csvscript")

    # Deduplicar conservando orden (la lista `nuevas` tiene 'open world' repetido).
    keywords = list(dict.fromkeys(nuevas))

    cabecera = list(columnasbd) + ["enlace"] + [_columna_boolean(k) for k in keywords]

    total = 0
    with open(args.salida, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=cabecera)
        writer.writeheader()
        for juego in scrape(max_paginas=args.paginas, delay_segundos=args.delay):
            fila = _fila(juego, keywords)
            # Adapta a los nombres exactos definidos en columnasbd (genero/titulo/descripcion/autor).
            writer.writerow(fila)
            total += 1

    log.info("CSV generado: %s (%d juegos, claveshtml=%s)", args.salida, total, claveshtml)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
