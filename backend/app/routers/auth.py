"""Login demo que emite tokens HS256 para el RBAC del servidor."""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import Usuario
from app.schemas import LoginEntrada, TokenSalida
from app.security import crear_token, verificar_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenSalida)
def iniciar_sesion(
    credenciales: LoginEntrada,
    db: Session = Depends(get_db),
) -> TokenSalida:
    """Valida credenciales demo y devuelve un Bearer token."""
    usuario = db.scalar(select(Usuario).where(Usuario.usuario == credenciales.usuario))
    if (
        usuario is None
        or not usuario.activo
        or not verificar_password(credenciales.password, usuario.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales invalidas.",
        )

    ajustes = get_settings()
    token = crear_token(
        usuario.usuario,
        usuario.rol,
        timedelta(minutes=ajustes.access_token_expire_minutes),
    )
    return TokenSalida(
        access_token=token,
        token_type="bearer",
        rol=usuario.rol,
        usuario=usuario.usuario,
    )
