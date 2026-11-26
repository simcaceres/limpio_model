"""Seguridad demo: PBKDF2 con salt y JWT HS256 (PyJWT o HMAC stdlib)."""

import base64
import binascii
import hashlib
import hmac
import json
import secrets
import time
from datetime import datetime, timedelta, timezone
from typing import Any

from app.config import get_settings

try:  # PyJWT es opcional: si no esta, se usa HMAC puro de la stdlib.
    import jwt as _pyjwt
except ImportError:  # pragma: no cover - depende del entorno de instalacion
    _pyjwt = None

_PREFIJO_HASH = "pbkdf2_sha256"
_ITERACIONES = 200_000
_SAL_DEMO = b"limpio-demo-salt"


class TokenInvalidoError(Exception):
    """El token no existe, esta vencido o su firma no es valida."""


def hash_password(password: str, salt: bytes | None = None) -> str:
    """Devuelve pbkdf2_sha256$iteraciones$salt$digest en base64."""
    sal = salt if salt is not None else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), sal, _ITERACIONES)
    return "{}${}${}${}".format(
        _PREFIJO_HASH,
        _ITERACIONES,
        base64.b64encode(sal).decode("ascii"),
        base64.b64encode(digest).decode("ascii"),
    )


def hash_demo(password: str) -> str:
    """Hash determinista compatible con la siembra de db-agent."""
    return hash_password(password, salt=_SAL_DEMO)


def verificar_password(password: str, hash_guardado: str) -> bool:
    """Compara en tiempo constante sin exponer el hash."""
    try:
        prefijo, iteraciones_texto, sal_b64, digest_b64 = hash_guardado.split("$")
        if prefijo != _PREFIJO_HASH:
            return False
        iteraciones = int(iteraciones_texto)
        if not 1 <= iteraciones <= 1_000_000:
            return False
        sal = base64.b64decode(sal_b64, validate=True)
        esperado = base64.b64decode(digest_b64, validate=True)
        candidato = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), sal, iteraciones
        )
        return hmac.compare_digest(candidato, esperado)
    except (ValueError, binascii.Error):
        return False


def _b64url(datos: bytes) -> str:
    return base64.urlsafe_b64encode(datos).rstrip(b"=").decode("ascii")


def _b64url_decodificar(texto: str) -> bytes:
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def _firmar(signing_input: str, secreto: str) -> str:
    return _b64url(hmac.new(secreto.encode("utf-8"), signing_input.encode("ascii"), hashlib.sha256).digest())


def _codificar_stdlib(payload: dict[str, Any], secreto: str) -> str:
    cabecera = _b64url(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode("utf-8"))
    cuerpo = _b64url(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{cabecera}.{cuerpo}"
    return f"{signing_input}.{_firmar(signing_input, secreto)}"


def _decodificar_stdlib(token: str, secreto: str) -> dict[str, Any]:
    partes = token.split(".")
    if len(partes) != 3:
        raise TokenInvalidoError("Token malformado.")
    cabecera = json.loads(_b64url_decodificar(partes[0]))
    if cabecera.get("alg") != "HS256":
        raise TokenInvalidoError("Algoritmo de token no permitido.")
    signing_input = f"{partes[0]}.{partes[1]}"
    if not hmac.compare_digest(_firmar(signing_input, secreto), partes[2]):
        raise TokenInvalidoError("Firma del token no valida.")
    payload = json.loads(_b64url_decodificar(partes[1]))
    expiracion = payload.get("exp")
    if expiracion is None or time.time() >= float(expiracion):
        raise TokenInvalidoError("Token expirado.")
    return payload


def crear_token(usuario: str, rol: str, duracion: timedelta) -> str:
    """Firma un token HS256 con sub, rol, iat y exp."""
    ahora = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": usuario,
        "rol": rol,
        "iat": int(ahora.timestamp()),
        "exp": int((ahora + duracion).timestamp()),
    }
    ajustes = get_settings()
    if _pyjwt is not None:
        return str(_pyjwt.encode(payload, ajustes.secret_key, algorithm=ajustes.algorithm))
    return _codificar_stdlib(payload, ajustes.secret_key)


def decodificar_token(token: str) -> dict[str, Any]:
    """Valida firma, algoritmo y expiracion; lanza TokenInvalidoError."""
    ajustes = get_settings()
    if _pyjwt is not None:
        try:
            return dict(
                _pyjwt.decode(
                    token,
                    ajustes.secret_key,
                    algorithms=[ajustes.algorithm],
                    options={"require": ["exp", "sub", "rol"]},
                )
            )
        except _pyjwt.PyJWTError as exc:
            raise TokenInvalidoError("Token no valido.") from exc
    try:
        return _decodificar_stdlib(token, ajustes.secret_key)
    except (ValueError, TypeError, binascii.Error) as exc:
        raise TokenInvalidoError("Token no valido.") from exc
