# Backend FastAPI + PostgreSQL (`backend/`)

> Estado real del proyecto (25 de noviembre de 2026): la app Android consume un **backend real** FastAPI + PostgreSQL. El servidor Python de `tools/mock_api/` queda **solo como contrato de referencia** (esquema JSON y datos de ejemplo); ya no es la API que debe levantarse para la pantalla «Documentos en línea».
>
> Credenciales: en esta guía solo aparecen **marcadores de demostración académica**. Los valores que sirven para prácticas están en `backend/.env.example` y en los usuarios demo sembrados. No se escriben contraseñas reales ni secretos en este repositorio.

## 1. Arquitectura

```mermaid
flowchart LR
    A[App Android<br/>Compose + ViewModel + Repository] -->|Retrofit / Gson / OkHttp| B[FastAPI<br/>backend/app/main.py]
    B --> C[Routers<br/>documentos.py / auth.py]
    C --> D[Schemas Pydantic<br/>alias camelCase = DocumentoDto.kt]
    D --> E[SQLAlchemy<br/>database.py + models.py]
    E --> F[(PostgreSQL<br/>limpio_documentos)]
    B --> G[Seguridad<br/>security.py + dependencies.py]
    G --> E
    B --> H[Seed idempotente<br/>seed.py ← tools/mock_api/documentos.json]
    H --> F
```

Archivos reales (todos dentro de `backend/`):

| Archivo | Responsabilidad |
|---|---|
| `app/main.py` | Aplicación FastAPI. Registra routers, CORS, `lifespan` que llama a `inicializar_base()`, manejador de validación (400), `/health` y documentación OpenAPI `/docs`. |
| `app/routers/documentos.py` | `GET /documentos`, `POST /documentos`, `GET /documentos/{id}`, `PUT /documentos/{id}`, `DELETE /documentos/{id}`. |
| `app/routers/auth.py` | `POST /auth/login`: valida usuario demo y devuelve un token Bearer. |
| `app/schemas.py` | Contratos Pydantic con alias `camelCase` idénticos a `DocumentoDto.kt` (`usuarioId`, `versionActual`, `fechaVencimiento`, `archivoNombre`). Rechaza campos extra y valida fechas ISO `YYYY-MM-DD`. |
| `app/security.py` | Contraseñas con PBKDF2-HMAC-SHA256 (200 000 iteraciones) y JWT HS256 (PyJWT, con fallback HMAC de la stdlib). El token lleva `sub`, `rol`, `iat` y `exp`. |
| `app/dependencies.py` | Bearer opcional en lecturas; `401` si el token falta/no sirve en operaciones protegidas, `403` si el rol no es `admin`. |
| `app/database.py` | Motor SQLAlchemy creado desde `DATABASE_URL` y una sesión por petición. |
| `app/config.py` | Configación leída del entorno o de `backend/.env` (sin secretos reales en el código). |
| `app/seed.py` | Siembra idempotente: crea tablas con `create_all(checkfirst=True)`, inserta los usuarios demo y los 6 documentos de `tools/mock_api/documentos.json`; repetir el arranque no duplica filas. |
| `db/schema.sql`, `db/seed.sql` | Alternativa SQL del esquema y los datos (útil para verificación con `psql`). |
| `tests/test_smoke.py` | 4 pruebas de humo del contrato, `/health`, `/docs`, login/RBAC y validación (SQLite en memoria). |

## 2. Endpoints reales

| Método | Ruta | Acceso | Resultado |
|---|---|---|---|
| `GET` | `/documentos` | Público (Bearer opcional) | Array de documentos con las 10 claves en orden estable. Es el mismo contrato que el mock. |
| `GET` | `/documentos/{id}` | Público (Bearer opcional) | 200 con un documento; 404 si no existe. |
| `GET` | `/health` | Público | `{"status":"ok"}`. |
| `GET` | `/docs` | Público | Swagger UI interactiva (también `/openapi.json`). |
| `POST` | `/auth/login` | Público | `access_token`, `token_type=bearer`, `rol`, `usuario`. |
| `POST` | `/documentos` | Solo `admin` | 201 con el documento creado. |
| `PUT` | `/documentos/{id}` | Solo `admin` | 200 con el documento reemplazado; 404 si no existe. |
| `DELETE` | `/documentos/{id}` | Solo `admin` | 204 sin cuerpo; 404 si no existe. |

Códigos de error: **400** validación Pydantic (por ejemplo una fecha `31-12-2026`), **401** token ausente/inválido/expirado, **403** rol sin permiso, **404** documento inexistente.

### Usuarios demo (SOLO demostración académica)

| Usuario | Clave | Rol |
|---|---|---|
| `admin` | `admin123` | `admin` (puede crear, editar y borrar) |
| `cliente` | `cliente123` | `cliente` (solo lectura) |

> **Advertencia:** son credenciales de práctica, públicas y sembradas automáticamente. No son cuentas reales. No las reutilices en un servicio expuesto: cambia o elimina estos usuarios y genera tu propio `SECRET_KEY` antes de cualquier despliegue.

Ejemplo de login (marcadores demo):

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"usuario":"admin","password":"admin123"}'
```

## 3. Configuración por entorno (`DATABASE_URL` y `SECRET_KEY`)

Copia `backend/.env.example` a `backend/.env` y ajusta **dos valores como mínimo**:

```dotenv
# Windows + docker compose (Postgres 17 en el puerto host 5432):
DATABASE_URL=postgresql://<USUARIO_DEMO>:<CLAVE_DEMO_DEL_ENV_EXAMPLE>@localhost:5432/limpio_documentos

# Linux de verificación, compartiendo el Postgres local en 5433:
# DATABASE_URL=postgresql://<USUARIO_DEMO>:<CLAVE_DEMO_DEL_ENV_EXAMPLE>@localhost:5433/limpio_documentos
# En este equipo de trabajo el compose publica 5434 (5432/5433 ocupados): DATABASE_URL debe usar localhost:5434.

SECRET_KEY=<VALOR_ALEATORIO_GENERADO_POR_TI>
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGINS=["*"]
```

- **`DATABASE_URL` depende del entorno.** En Windows con `docker compose up -d db` el contenedor `postgres:17` publica el puerto host **5432**. En este equipo de verificación, la base local es **PostgreSQL 16.15 en el puerto 5433**. Si el host ya usa 5432, cambia el mapeo en `backend/docker-compose.yml` (lado izquierdo) y el puerto de `DATABASE_URL` a la vez.
- **`SECRET_KEY` requerido para uso real y aleatorio.** El valor que viene en `.env.example` (y el valor de respaldo de `app/config.py`) es un texto de demostración **previsible**: permite fabricar tokens. Genera uno propio, por ejemplo:

  ```bash
  python3 -c "import secrets; print(secrets.token_urlsafe(32))"
  # Windows: py -3.13 -c "import secrets; print(secrets.token_urlsafe(32))"
  ```

  Pega el resultado en `.env`. No lo compartas ni lo subas a Git.
- `CORS_ORIGINS=["*"]` y el usuario/password de la BD son `*` / demo solo para práctica: restringe ambos en cualquier despliegue real.
- **No hay secretos reales en el repositorio.** `.env`, `local.properties`, `*.jks` y el archivo local de credenciales de firma quedan fuera de Git (ver [.gitignore](../.gitignore) y la [guía de release firmada](RELEASE_FIRMADA.md)). Si ya publicaste una credencial, borrarla del último commit no basta: Git conserva el historial; hay que rotarla.

## 4. Arranque en Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # editar DATABASE_URL y SECRET_KEY

# Opción A: Postgres 17 en contenedor (puerto host 5434 en este equipo; 5432 era el entorno Windows histórico)
docker compose up -d db
docker compose ps           # esperar a que el healthcheck diga healthy

# Opción B: usar un Postgres local ya instalado (en este equipo, 16.15 en 5433)
# dejar DATABASE_URL apuntando a :5433 y no levantar el contenedor

uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Verificación rápida en otra terminal:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/documentos
python -m pytest -q        # 4 pruebas, 0 fallos
```

Abre `http://localhost:8000/docs` para probar los endpoints desde Swagger.

## 5. Arranque en Windows (Python 3.13)

Desde una terminal (CMD o PowerShell) situada en `backend/`:

```bat
cd backend
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
docker compose up -d db
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

También existe `run_backend.bat`, que reutiliza o crea `.venv`, copia `.env.example` si no hay `.env`, instala dependencias y levanta uvicorn. **Revisa `.env` antes de usarlo**: reemplaza los valores demo.

- Si no usas Docker, instala PostgreSQL local y apunta `DATABASE_URL` a él; no hace falta el contenedor.
- **Firewall de Windows:** crear una regla entrante para **TCP 8000** (perfil privado) para que el emulador, el celular u otro PC puedan llegar al backend.
- `ipconfig` muestra la **IP LAN del PC que corre el backend**: esa es la que deben usar los otros dispositivos.

## 6. Configuración del cliente Android

La URL base **no está escrita en `ApiConfig.kt`**. `app/build.gradle.kts` lee la propiedad `api.base.url` de `local.properties` (en la raíz del repositorio) y genera `BuildConfig.API_BASE_URL`; `ApiConfig.kt` solo consume ese valor.

```properties
# local.properties (no versionado; Android Studio ya lo crea con sdk.dir)
sdk.dir=<ruta local del SDK>
api.base.url=http://10.0.2.2:8000/
```

- **Valor por defecto:** `http://10.0.2.2:8000/` si la propiedad no existe. Es lo que usa el emulador para llegar al PC anfitrión.
- **Cambiar de emulador, a otro PC o a HTTPS no exige editar `ApiConfig.kt` ni recompilar código fuente:** se cambia `api.base.url` y Gradle regenera `BuildConfig` al sincronizar. La misma fuente sirve para todos los escenarios.
- **Emulador Android:** `10.0.2.2:8000`. **Celular/otro PC por Wi-Fi:** la IP LAN de quien corre el backend, por ejemplo `http://192.168.1.10:8000/`.
- `localhost` / `127.0.0.1` dentro del teléfono o emulador significa *ese propio dispositivo*, no el PC. Para USB se puede usar `adb reverse tcp:8000 tcp:8000` con `http://127.0.0.1:8000/`, pero la URL sigue saliendo de `local.properties`.

### HTTPS vs HTTP (whitelist cleartext)

- Con **HTTPS** no hay que tocar `app/src/main/res/xml/network_security_config.xml`: el tráfico cifrado no necesita excepción de cleartext.
- Con **HTTP a una IP LAN**, agregar esa IP **dentro del `domain-config` existente** de `app/src/main/res/xml/network_security_config.xml`:

  ```xml
  <domain-config cleartextTrafficPermitted="true">
      <domain includeSubdomains="false">10.0.2.2</domain>
      <domain includeSubdomains="false">localhost</domain>
      <domain includeSubdomains="false">127.0.0.1</domain>
      <domain includeSubdomains="false">192.168.1.10</domain><!-- IP LAN del PC -->
  </domain-config>
  ```

- **No** cambiar `<base-config cleartextTrafficPermitted="false" />` a `true`: eso habilitaría tráfico en claro para todo el mundo. La política es una allowlist mínima.

## 7. Verificación y solución de problemas

Estado verificado en este repositorio: `pytest -q` → 4/4; comprobaciones HTTP sobre uvicorn → 36/36; `GET /documentos` idéntico campo a campo a `tools/mock_api/documentos.json`; 104/104 pruebas JVM en Android.

| Síntoma | Causa probable | Qué revisar |
|---|---|---|
| `Connection refused` desde el emulador | Backend apagado o URL incorrecta | `uvicorn` corriendo en `0.0.0.0:8000`, firewall TCP 8000 y `api.base.url=http://10.0.2.2:8000/`. |
| `Connection refused` desde el celular | Firewall o IP equivocada | Regla entrante TCP 8000 e IP LAN real (`ipconfig`). |
| Error de tráfico cleartext en Android 9+ | Falta la IP en la whitelist | Agregar el dominio IP al `domain-config` del XML; NO habilitar cleartext global. |
| `401` al crear/editar/borrar | Falta token o expiró | `POST /auth/login` y enviar `Authorization: Bearer <token>`. |
| `403` al crear/editar/borrar | Rol `cliente` | Usar el usuario demo `admin` (práctica académica). |
| `400` en `POST`/`PUT` | Validación Pydantic | Revisar alias camelCase y fecha `YYYY-MM-DD`. |
| `/documentos` vacío al arrancar | Siembra fallida | Revisar `DATABASE_URL`, que la BD exista y los logs de `inicializar_base()`. |

## 8. Lecturas relacionadas

- [README principal](../README.md) — resumen de arquitectura, endpoints y estado del proyecto.
- [Release firmada](RELEASE_FIRMADA.md) — APK firmado, checklist de la guía Semana 15 y verificación con `apksigner`.
- [Integración API REST (IT3)](INTEGRACION_API_IT3.md) — origen histórico del contrato `GET /documentos`.
- [README del mock](../../tools/mock_api/README.md) — contrato de referencia; **ya no es el backend de la app**.
