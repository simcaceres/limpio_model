"""Aplicacion FastAPI del backend demo academico limpio_model."""

import logging
from collections.abc import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.config import get_settings
from app.routers import auth, documentos
from app.seed import inicializar_base

logger = logging.getLogger("limpio.backend")

_ajustes = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Prepara tablas y datos demo antes de aceptar peticiones."""
    inicializar_base()
    logger.info("Backend demo iniciado; /docs disponible para explorar la API.")
    yield


app = FastAPI(
    title="API Documentos limpio_model",
    description=(
        "Backend de demostracion academica para la app Android. "
        "Usuarios demo: admin/admin123 (admin) y cliente/cliente123 (cliente)."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_ajustes.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validacion_incorrecta(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Errores de validacion Pydantic como 400 (Bad Request)."""
    return JSONResponse(
        status_code=400,
        content={
            "detail": "Solicitud invalida.",
            "errors": jsonable_encoder(exc.errors()),
        },
    )


app.include_router(documentos.router)
app.include_router(auth.router)


@app.get("/health", tags=["salud"], summary="Estado del servicio")
def health() -> dict[str, str]:
    """Comprobacion simple de que el proceso esta vivo."""
    return {"status": "ok"}
