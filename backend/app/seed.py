"""Siembra demo idempotente: usuarios y documentos del mock JSON."""

import json
import logging
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import Documento, Usuario
from app.schemas import DocumentoSalida
from app.security import hash_demo

logger = logging.getLogger(__name__)

USUARIOS_DEMO: tuple[tuple[str, str, str], ...] = (
    ("admin", "admin123", "admin"),
    ("cliente", "cliente123", "cliente"),
)
ARCHIVO_SEED = Path(__file__).resolve().parents[2] / "tools" / "mock_api" / "documentos.json"


def sembrar_usuarios(db: Session) -> None:
    """Crea solo los usuarios demo que falten; no sobrescribe cambios."""
    for nombre, password, rol in USUARIOS_DEMO:
        existente = db.scalar(select(Usuario).where(Usuario.usuario == nombre))
        if existente is None:
            db.add(
                Usuario(
                    usuario=nombre,
                    password_hash=hash_demo(password),
                    rol=rol,
                    activo=True,
                )
            )


def _leer_documentos_seed() -> list[dict[str, Any]]:
    datos: Any = json.loads(ARCHIVO_SEED.read_text(encoding="utf-8"))
    if not isinstance(datos, list):
        raise ValueError("El archivo de siembra debe contener un array JSON.")
    return datos


def sembrar_documentos(db: Session) -> None:
    """Inserta por id los documentos que falten; repetir no duplica filas."""
    for fila in _leer_documentos_seed():
        documento = DocumentoSalida.model_validate(fila)
        if db.get(Documento, documento.id) is not None:
            continue
        db.add(
            Documento(
                id=documento.id,
                usuario_id=documento.usuario_id,
                propietario=documento.propietario,
                categoria=documento.categoria,
                titulo=documento.titulo,
                estado=documento.estado,
                version_actual=documento.version_actual,
                fecha_vencimiento=documento.fecha_vencimiento,
                dependencia=documento.dependencia,
                archivo_nombre=documento.archivo_nombre,
            )
        )


def inicializar_base() -> None:
    """Crea tablas si no existen y siembra datos demo una sola vez."""
    Base.metadata.create_all(bind=engine, checkfirst=True)
    with SessionLocal() as db:
        try:
            sembrar_usuarios(db)
            sembrar_documentos(db)
            db.commit()
        except (SQLAlchemyError, OSError, ValueError) as exc:
            db.rollback()
            logger.error("No se pudo inicializar la base demo", exc_info=True)
            raise RuntimeError("No se pudo inicializar la base de datos.") from exc
