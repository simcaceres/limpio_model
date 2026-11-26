"""CRUD de documentos con el contrato JSON de la app Android."""

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import exigir_admin, usuario_opcional
from app.models import Documento
from app.schemas import DocumentoEntrada, DocumentoSalida

router = APIRouter(prefix="/documentos", tags=["documentos"])


def _buscar_documento(db: Session, documento_id: int) -> Documento:
    documento = db.get(Documento, documento_id)
    if documento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Documento {documento_id} no encontrado.",
        )
    return documento


@router.get("", response_model=list[DocumentoSalida])
def listar_documentos(
    db: Session = Depends(get_db),
    _usuario: object = Depends(usuario_opcional),
) -> list[DocumentoSalida]:
    """Devuelve el array completo en el orden del contrato movil."""
    filas = db.scalars(select(Documento).order_by(Documento.id.asc())).all()
    return [DocumentoSalida.model_validate(fila) for fila in filas]


@router.post("", response_model=DocumentoSalida, status_code=status.HTTP_201_CREATED)
def crear_documento(
    payload: DocumentoEntrada,
    db: Session = Depends(get_db),
    _admin: object = Depends(exigir_admin),
) -> DocumentoSalida:
    """Crea un documento; requiere rol admin."""
    ultimo_id = db.scalar(select(func.coalesce(func.max(Documento.id), 0)))
    documento = Documento(id=int(ultimo_id or 0) + 1, **payload.model_dump())
    db.add(documento)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo crear el documento (identificador duplicado).",
        ) from exc
    db.refresh(documento)
    return DocumentoSalida.model_validate(documento)


@router.get("/{documento_id}", response_model=DocumentoSalida)
def obtener_documento(
    documento_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    _usuario: object = Depends(usuario_opcional),
) -> DocumentoSalida:
    """Devuelve un documento por id; 404 si no existe."""
    return DocumentoSalida.model_validate(_buscar_documento(db, documento_id))


@router.put("/{documento_id}", response_model=DocumentoSalida)
def reemplazar_documento(
    payload: DocumentoEntrada,
    documento_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    _admin: object = Depends(exigir_admin),
) -> DocumentoSalida:
    """Reemplaza todos los campos editables; requiere rol admin."""
    documento = _buscar_documento(db, documento_id)
    for clave, valor in payload.model_dump().items():
        setattr(documento, clave, valor)
    db.commit()
    db.refresh(documento)
    return DocumentoSalida.model_validate(documento)


@router.delete("/{documento_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_documento(
    documento_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    _admin: object = Depends(exigir_admin),
) -> Response:
    """Elimina un documento; requiere rol admin."""
    documento = _buscar_documento(db, documento_id)
    db.delete(documento)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
