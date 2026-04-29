"""Modelo SQLAlchemy de un juego scrapeado de itch.io."""
from sqlalchemy import Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from config import columnasbd


class Base(DeclarativeBase):
    pass


class Juego(Base):
    __tablename__ = "juegos"
    __table_args__ = (UniqueConstraint("titulo", "autor", name="uq_titulo_autor"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    genero: Mapped[str | None] = mapped_column(String(255), nullable=True)
    titulo: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    autor: Mapped[str | None] = mapped_column(String(255), nullable=True)
    enlace: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    def __repr__(self) -> str:
        return f"<Juego {self.titulo!r} by {self.autor!r}>"


assert set(columnasbd).issubset({c.name for c in Juego.__table__.columns}), (
    "El modelo Juego no cubre todas las columnas declaradas en Estructura.py"
)
