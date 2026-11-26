"""Configuracion del backend: secretos solo desde el entorno, nunca en codigo."""

import secrets
import sys
from functools import lru_cache
from urllib.parse import quote

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_USUARIO_DB = "limpio_app"
_URL_DB_SIN_PASSWORD = "postgresql://limpio_app@localhost:5432/limpio_documentos"
_MARCADOR_PLACEHOLDER = "CAMBIAR_AQUI"


class Settings(BaseSettings):
    """Valores leidos de .env o del entorno del proceso."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: str = _URL_DB_SIN_PASSWORD
    postgres_password: str | None = None
    secret_key: str = ""
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: list[str] = ["*"]

    @model_validator(mode="after")
    def resolver_secretos(self) -> "Settings":
        """Toma los secretos del entorno sin fijar valores en el codigo."""
        self._inyectar_password_db()
        self._asegurar_secret_key()
        return self

    def _inyectar_password_db(self) -> None:
        """Usa POSTGRES_PASSWORD solo si DATABASE_URL no vino del entorno."""
        if "database_url" in self.model_fields_set or not self.postgres_password:
            return
        credenciales = f"{_USUARIO_DB}:{quote(self.postgres_password, safe='')}@"
        self.database_url = self.database_url.replace(
            "postgresql://", f"postgresql://{credenciales}", 1
        )

    def _asegurar_secret_key(self) -> None:
        """Genera una clave temporal si no hay una real configurada."""
        if self.secret_key.strip() and _MARCADOR_PLACEHOLDER not in self.secret_key:
            return
        self.secret_key = secrets.token_urlsafe(48)
        print(
            "AVISO: SECRET_KEY no configurada; se genero una clave aleatoria en memoria. "
            "Los tokens JWT se invalidaran al reiniciar el backend.",
            file=sys.stderr,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Devuelve la configuracion unica del proceso."""
    return Settings()
