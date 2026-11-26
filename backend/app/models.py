"""Modelos ORM: espejo del esquema de backend/db/schema.sql."""

from sqlalchemy import BigInteger, Boolean, CheckConstraint, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Usuario(Base):
    """Usuario demo con rol admin o cliente."""

    __tablename__ = "usuarios"
    __table_args__ = (
        CheckConstraint("rol IN ('admin', 'cliente')", name="usuarios_rol_check"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    usuario: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    rol: Mapped[str] = mapped_column(String(20), nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class Documento(Base):
    """Documento del dominio; ids explicitos para conservar la siembra JSON."""

    __tablename__ = "documentos"
    __table_args__ = (
        Index("idx_documentos_usuario_id", "usuario_id"),
        Index("idx_documentos_estado", "estado"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    usuario_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    propietario: Mapped[str] = mapped_column(Text, nullable=False)
    categoria: Mapped[str] = mapped_column(Text, nullable=False)
    titulo: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(Text, nullable=False)
    version_actual: Mapped[int] = mapped_column(Integer, nullable=False)
    fecha_vencimiento: Mapped[str | None] = mapped_column(Text, nullable=True)
    dependencia: Mapped[str] = mapped_column(Text, nullable=False)
    archivo_nombre: Mapped[str | None] = mapped_column(Text, nullable=True)
