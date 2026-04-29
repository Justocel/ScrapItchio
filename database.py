"""Setup del engine y la sesión de SQLAlchemy."""
import logging

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import OperationalError, ProgrammingError
from sqlalchemy.orm import Session, sessionmaker

from config import DATABASE_URL
from models import Base

logger = logging.getLogger(__name__)

engine = create_engine(DATABASE_URL, echo=False, future=True, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def ensure_database_exists() -> None:
    """Crea la BD destino si no existe, conectándose a la admin DB 'postgres'."""
    url = make_url(DATABASE_URL)
    target = url.database
    if not target:
        return

    admin_url = url.set(database="postgres")
    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT", future=True)
    try:
        with admin_engine.connect() as conn:
            existe = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :n"),
                {"n": target},
            ).scalar()
            if existe:
                return
            logger.info("Creando base de datos %r…", target)
            conn.execute(text(f'CREATE DATABASE "{target}"'))
    finally:
        admin_engine.dispose()


def init_db() -> None:
    try:
        ensure_database_exists()
    except (OperationalError, ProgrammingError) as exc:
        logger.warning("No se pudo crear la BD automáticamente: %s", exc)
    logger.info("Creando tablas si no existen en %s", engine.url.render_as_string(hide_password=True))
    Base.metadata.create_all(engine)


def get_session() -> Session:
    return SessionLocal()
