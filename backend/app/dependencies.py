"""Dependencias de autenticacion y autorizacion (RBAC en servidor)."""

from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.security import TokenInvalidoError, decodificar_token

_esquema_bearer = HTTPBearer(
    auto_error=False, description="Token Bearer devuelto por POST /auth/login"
)
_ROLES_VALIDOS = frozenset({"admin", "cliente"})
_NO_AUTORIZADO = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Se requiere un token Bearer valido.",
    headers={"WWW-Authenticate": "Bearer"},
)


class UsuarioActual(BaseModel):
    """Identidad autenticada extraida del token."""

    usuario: str
    rol: str


def usuario_actual(
    credenciales: HTTPAuthorizationCredentials | None = Depends(_esquema_bearer),
) -> UsuarioActual:
    """Valida el token y devuelve la identidad; 401 si falta o no sirve."""
    if credenciales is None or credenciales.scheme.lower() != "bearer":
        raise _NO_AUTORIZADO
    try:
        payload = decodificar_token(credenciales.credentials)
    except TokenInvalidoError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    usuario = payload.get("sub")
    rol = payload.get("rol")
    if not isinstance(usuario, str) or rol not in _ROLES_VALIDOS:
        raise _NO_AUTORIZADO
    return UsuarioActual(usuario=usuario, rol=str(rol))


def usuario_opcional(
    credenciales: HTTPAuthorizationCredentials | None = Depends(_esquema_bearer),
) -> UsuarioActual | None:
    """GET publico: si hay token se valida; si no, se permite el acceso."""
    if credenciales is None:
        return None
    return usuario_actual(credenciales)


def require_role(*roles: str) -> Callable[..., UsuarioActual]:
    """Fabrica de dependencias que exige uno de los roles indicados."""
    roles_permitidos = frozenset(roles)

    def dependency(
        usuario: UsuarioActual = Depends(usuario_actual),
    ) -> UsuarioActual:
        if usuario.rol not in roles_permitidos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"El rol '{usuario.rol}' no puede realizar esta operacion.",
            )
        return usuario

    return dependency


exigir_admin = require_role("admin")
