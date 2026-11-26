"""Pruebas de humo del contrato, login y RBAC (SQLite en memoria)."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.seed import sembrar_documentos, sembrar_usuarios

CLAVES_CONTRATO = [
    "id",
    "usuarioId",
    "propietario",
    "categoria",
    "titulo",
    "estado",
    "versionActual",
    "fechaVencimiento",
    "dependencia",
    "archivoNombre",
]

NUEVO_DOCUMENTO = {
    "usuarioId": 1,
    "propietario": "Prueba QA",
    "categoria": "CONTRATO",
    "titulo": "Documento de prueba",
    "estado": "VIGENTE",
    "versionActual": 1,
    "fechaVencimiento": None,
    "dependencia": "Recursos Humanos",
    "archivoNombre": None,
}


@pytest.fixture
def cliente() -> Iterator[TestClient]:
    """Aísla cada prueba con una BD SQLite en memoria y datos sembrados."""
    motor = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=motor)
    sesion = sessionmaker(bind=motor, expire_on_commit=False)

    def get_db_de_prueba() -> Iterator[Session]:
        with sesion() as db:
            yield db

    with sesion() as db:
        sembrar_usuarios(db)
        sembrar_documentos(db)
        db.commit()

    app.dependency_overrides[get_db] = get_db_de_prueba
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        motor.dispose()


def _token(cliente: TestClient, usuario: str, password: str) -> str:
    respuesta = cliente.post(
        "/auth/login", json={"usuario": usuario, "password": password}
    )
    assert respuesta.status_code == 200
    return str(respuesta.json()["access_token"])


def test_get_documentos_contrato(cliente: TestClient) -> None:
    respuesta = cliente.get("/documentos")
    assert respuesta.status_code == 200
    documentos = respuesta.json()
    assert isinstance(documentos, list)
    assert len(documentos) == 6
    assert list(documentos[0].keys()) == CLAVES_CONTRATO
    assert documentos[0] == {
        "id": 1,
        "usuarioId": 1,
        "propietario": "Ana Pérez",
        "categoria": "CONTRATO",
        "titulo": "Contrato de trabajo 2026",
        "estado": "VIGENTE",
        "versionActual": 1,
        "fechaVencimiento": "2026-12-31",
        "dependencia": "Atención Primaria",
        "archivoNombre": "contrato_ana_perez_2026.pdf",
    }


def test_salud_y_documentacion(cliente: TestClient) -> None:
    assert cliente.get("/health").json() == {"status": "ok"}
    assert cliente.get("/docs").status_code == 200


def test_login_y_rbac(cliente: TestClient) -> None:
    token_admin = _token(cliente, "admin", "admin123")
    token_cliente = _token(cliente, "cliente", "cliente123")
    cabecera_admin = {"Authorization": f"Bearer {token_admin}"}
    cabecera_cliente = {"Authorization": f"Bearer {token_cliente}"}

    assert cliente.get("/documentos", headers=cabecera_cliente).status_code == 200
    assert cliente.post("/documentos", json=NUEVO_DOCUMENTO).status_code == 401
    assert (
        cliente.post(
            "/documentos", json=NUEVO_DOCUMENTO, headers=cabecera_cliente
        ).status_code
        == 403
    )

    creado = cliente.post(
        "/documentos", json=NUEVO_DOCUMENTO, headers=cabecera_admin
    )
    assert creado.status_code == 201
    documento_id = creado.json()["id"]
    assert list(creado.json().keys()) == CLAVES_CONTRATO

    assert cliente.get(f"/documentos/{documento_id}").status_code == 200
    actualizado = cliente.put(
        f"/documentos/{documento_id}",
        json={**NUEVO_DOCUMENTO, "titulo": "Titulo actualizado"},
        headers=cabecera_admin,
    )
    assert actualizado.status_code == 200
    assert actualizado.json()["titulo"] == "Titulo actualizado"

    assert cliente.delete(f"/documentos/{documento_id}").status_code == 401
    assert (
        cliente.delete(
            f"/documentos/{documento_id}", headers=cabecera_admin
        ).status_code
        == 204
    )
    assert cliente.get(f"/documentos/{documento_id}").status_code == 404


def test_validacion_devuelve_400(cliente: TestClient) -> None:
    token_admin = _token(cliente, "admin", "admin123")
    respuesta = cliente.post(
        "/documentos",
        json={**NUEVO_DOCUMENTO, "fechaVencimiento": "31-12-2026"},
        headers={"Authorization": f"Bearer {token_admin}"},
    )
    assert respuesta.status_code == 400
