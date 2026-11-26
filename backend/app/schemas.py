"""Contratos Pydantic: alias camelCase identicos a DocumentoDto.kt."""

from datetime import date
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CategoriaDocumento(str, Enum):
    """Categorias del dominio Android (Enums.kt)."""

    CONTRATO = "CONTRATO"
    CERTIFICADO = "CERTIFICADO"
    PERMISO = "PERMISO"
    LICENCIA_MEDICA = "LICENCIA_MEDICA"
    ANTECEDENTE_SENSIBLE = "ANTECEDENTE_SENSIBLE"
    REPORTE = "REPORTE"


class EstadoDocumento(str, Enum):
    """Estados del dominio Android (Enums.kt)."""

    VIGENTE = "VIGENTE"
    PENDIENTE_REVISION = "PENDIENTE_REVISION"
    APROBADO = "APROBADO"
    RECHAZADO = "RECHAZADO"
    ARCHIVADO = "ARCHIVADO"


class DocumentoEntrada(BaseModel):
    """Cuerpo aceptado por POST/PUT; no incluye el id (lo asigna el servidor)."""

    model_config = ConfigDict(
        populate_by_name=True, use_enum_values=True, extra="forbid"
    )

    usuario_id: int = Field(alias="usuarioId", gt=0)
    propietario: str = Field(min_length=1, max_length=200)
    categoria: CategoriaDocumento
    titulo: str = Field(min_length=1, max_length=300)
    estado: EstadoDocumento
    version_actual: int = Field(alias="versionActual", ge=1)
    fecha_vencimiento: str | None = Field(default=None, alias="fechaVencimiento")
    dependencia: str = Field(min_length=1, max_length=200)
    archivo_nombre: str | None = Field(default=None, alias="archivoNombre")

    @field_validator("propietario", "titulo", "dependencia")
    @classmethod
    def recortar_texto(cls, valor: str) -> str:
        """Rechaza cadenas vacias despues de quitar espacios."""
        resultado = valor.strip()
        if not resultado:
            raise ValueError("El texto no puede estar vacio.")
        return resultado

    @field_validator("fecha_vencimiento")
    @classmethod
    def validar_fecha(cls, valor: str | None) -> str | None:
        """Acepta null o una fecha ISO YYYY-MM-DD."""
        if not valor:
            return None
        try:
            date.fromisoformat(valor)
        except ValueError as exc:
            raise ValueError("fechaVencimiento debe ser YYYY-MM-DD.") from exc
        return valor

    @field_validator("archivo_nombre")
    @classmethod
    def normalizar_archivo(cls, valor: str | None) -> str | None:
        """Convierte cadena vacia en null para conservar el contrato."""
        return valor.strip() if valor and valor.strip() else None


class DocumentoSalida(BaseModel):
    """JSON exacto de GET /documentos, con las claves en orden estable."""

    model_config = ConfigDict(
        from_attributes=True, populate_by_name=True, use_enum_values=True
    )

    id: int
    usuario_id: int = Field(alias="usuarioId")
    propietario: str
    categoria: str
    titulo: str
    estado: str
    version_actual: int = Field(alias="versionActual")
    fecha_vencimiento: str | None = Field(default=None, alias="fechaVencimiento")
    dependencia: str
    archivo_nombre: str | None = Field(default=None, alias="archivoNombre")


class LoginEntrada(BaseModel):
    """Credenciales de los usuarios demo."""

    model_config = ConfigDict(extra="forbid")

    usuario: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=200)


class TokenSalida(BaseModel):
    """Respuesta de POST /auth/login."""

    access_token: str
    token_type: str = "bearer"
    rol: str
    usuario: str
