# Guía de defensa P3 — DSY1105 (`limpio_model`)

> Basada en la Aclaración Final P3 recibida el 30-11-2026 (`~/Descargas/notas_3/prueba nota.docx`), del profesor Bastián Lisperguer (Desarrollo de Aplicaciones Móviles).

## Avisos antes de empezar

- **No hay requerimientos nuevos**: la evaluación cubre solo lo trabajado y enviado durante el semestre. Estudia con las guías y actividades que ya tienes.
- **La defensa es individual**: aunque el proyecto sea de equipo, cada persona debe explicarlo y hacer modificaciones sencillas por sí misma.
- **Sin inteligencia artificial ni apoyo de compañeros** durante la defensa.
- **No añadas funcionalidades nuevas a última hora**: no conviene arriesgar la estabilidad de lo que ya funciona. Tampoco hay que crear un backend nuevo.
- **Orden recomendado:** abrir → ejecutar → localizar → explicar → modificar algo sencillo → volver a comprobar.

## Arranque del backend (se hace fuera de Android Studio)

Android Studio solo compila y ejecuta la app: **no levanta el servidor**. El backend FastAPI se arranca en una terminal del sistema y debe quedar corriendo mientras pruebas la app.

```bash
cd ~/AndroidStudioProjects/limpio_model/backend
docker compose up -d --wait
nohup .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/limpio_backend_uvicorn.log 2>&1 &
```

Comprueba que responde:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/documentos
```

**Red:** en el PC usa `http://localhost:8000/...`. Desde el emulador la app usa `http://10.0.2.2:8000/`, que es el valor por defecto de `api.base.url`: **no lo cambies a `localhost`**. Que `curl http://10.0.2.2:8000/...` dé timeout desde el PC es normal: `10.0.2.2` solo existe dentro del emulador.

**Dispositivo físico:** si usas un móvil real, ejecuta `adb reverse tcp:8000 tcp:8000` y entonces la URL del móvil puede ser `http://localhost:8000/`; también puedes usar la IP de la LAN.

Ese `localhost` es solo dentro del móvil con `adb reverse`: no lo escribas en `api.base.url` del proyecto; la configuración de la app por defecto para el emulador es `10.0.2.2` y las pruebas de configuración rechazan el loopback del PC.

**Si falla** (desde la raíz del repositorio):

```bash
ss -ltnp | grep -E ':8000|:5434'
docker compose -f backend/docker-compose.yml ps
tail -n 20 /tmp/limpio_backend_uvicorn.log
```

Si 5432 o 5433 están ocupados, este equipo usa el puerto **5434**. No cambies solo un sitio: `backend/docker-compose.yml` y `DATABASE_URL` deben apuntar al mismo puerto. El archivo `.env` es local y está ignorado por Git.

> Deja el backend corriendo mientras pruebas la app; si reinicias la máquina hay que volver a levantarlo.

Cada punto siguiente tiene tres partes: qué debes poder decir/hacer, los archivos reales del proyecto y un comando o acción concreta para comprobarlo.

## Mapa rápido de los 7 puntos

| Punto exigido | Dónde está en tu proyecto | Cómo comprobarlo |
|---|---|---|
| 1. Integración con servicios externos | `app/src/main/java/com/example/gestiondocumental/data/remote/DocumentosApiService.kt`, `app/src/main/java/com/example/gestiondocumental/data/remote/ApiConfig.kt`, `app/src/main/java/com/example/gestiondocumental/data/remote/RedDocumentos.kt`, `app/src/main/java/com/example/gestiondocumental/data/remote/DocumentoDto.kt` y backend FastAPI en `backend/` | `curl http://localhost:8000/documentos`; abrir la pantalla «Documentos (API)» (ruta `documentos_api`) |
| 2. Flujo de arquitectura y estados | `ui/screens/DocumentosRemotosScreen.kt` → `viewmodel/DocumentosRemotosViewModel.kt` → `data/repository/DocumentosRemotosRepository.kt` → Retrofit → API; vuelta por `StateFlow` con `model/DocumentosRemotosUiState.kt`; ruta en `navigation/AppNavigation.kt` | Recorrer la pantalla con backend encendido y con backend apagado: `Cargando` → `Datos` o `Error` con **Reintentar** |
| 3. Modificación sencilla en tiempo real | `app/src/main/java/com/example/limpio_moviles/model/RegistroValidator.kt`, `app/src/main/java/com/example/gestiondocumental/model/Permisos.kt`, `app/src/main/java/com/example/gestiondocumental/data/remote/ApiConfig.kt`, `app/src/main/java/com/example/gestiondocumental/ui/screens/DocumentosRemotosScreen.kt`/`app/src/main/java/com/example/gestiondocumental/data/remote/DocumentoDto.kt`, `app/src/main/java/com/example/gestiondocumental/model/DocumentosRemotosUiState.kt` | Cambiar **una** cosa pequeña, ejecutar el test correspondiente y deshacer el cambio si hace falta |
| 4. Pruebas unitarias JUnit/Mockito | `app/src/test/java/com/example/limpio_moviles/` (33) y `app/src/test/java/com/example/gestiondocumental/` (71) | `./gradlew :app:testDebugUnitTest --console=plain --no-daemon` → 104/104 |
| 5. APK firmado | `app/build/outputs/apk/release/app-release.apk`; detalle en [docs/RELEASE_FIRMADA.md](RELEASE_FIRMADA.md) | `./gradlew :app:assembleRelease` y `apksigner verify --verbose --print-certs` |
| 6. Git y GitHub | Historial local del repositorio `limpio_model` | `git log --oneline -10`, `git status --short`, `git show --stat <hash>`, `git branch -a` |
| 7. Funcionamiento general | Proyecto, Gradle, app, tests, API y APK anteriores | Checklist previo de esta misma guía + `adb devices` si hay dispositivo |

## 1. Integración con servicios externos

**Qué debes poder decir/hacer.** Qué información pide la app (la lista de documentos), qué API y endpoint usa (`GET /documentos`), qué método HTTP (GET), la Base URL y el endpoint por separado, qué JSON llega y cómo se convierte en una `data class`, qué hace el `ApiService` y dónde se construye Retrofit. No hace falta crear un backend nuevo: ya existe uno en `backend/` (FastAPI).

**Archivos reales.**

- `app/src/main/java/com/example/gestiondocumental/data/remote/DocumentosApiService.kt`: interfaz con `@GET(ApiConfig.ENDPOINT_DOCUMENTOS)` y `suspend fun obtenerDocumentos(): List<DocumentoDto>`.
- `app/src/main/java/com/example/gestiondocumental/data/remote/ApiConfig.kt`: `BASE_URL = BuildConfig.API_BASE_URL` y `ENDPOINT_DOCUMENTOS = "documentos"`.
- `app/src/main/java/com/example/gestiondocumental/data/remote/RedDocumentos.kt`: Retrofit + Gson + OkHttp, con timeout de 10 s.
- `app/src/main/java/com/example/gestiondocumental/data/remote/DocumentoDto.kt`: `data class` que refleja el JSON recibido.
- `local.properties` (no versionado): `api.base.url`; por defecto `http://10.0.2.2:8000/` (el PC anfitrión visto desde el emulador).

**Comprueba con:**

```bash
curl http://localhost:8000/documentos
```

En la app: portal → módulo Gestión Documental → acceso con un usuario demo → pantalla «Documentos (API)». Si el backend no está encendido, arráncalo desde el `backend/` existente (instrucciones en [docs/BACKEND_FASTAPI_POSTGRES.md](BACKEND_FASTAPI_POSTGRES.md)); no crees otro.

## 2. Flujo de arquitectura y estados

**Qué debes poder decir/hacer.** Explicar el recorrido de ida y vuelta, y reconocer los tres estados `Cargando` → `Datos` → `Error`.

```mermaid
flowchart TD
    A[DocumentosRemotosScreen · Compose] --> B[DocumentosRemotosViewModel]
    B --> C[DocumentosRemotosRepository]
    C --> D[DocumentosApiService · Retrofit]
    D --> E[GET /documentos · backend FastAPI]
    E --> C
    C --> B
    B --> A
```

**Archivos reales** (todos bajo `app/src/main/java/com/example/gestiondocumental/`):

- `ui/screens/DocumentosRemotosScreen.kt`: observa el estado, aplica permisos por rol y ofrece **Reintentar**.
- `viewmodel/DocumentosRemotosViewModel.kt`: publica `StateFlow`, traduce `IOException`/`HttpException` a mensajes legibles y `cargar()` permite reintentar.
- `data/repository/DocumentosRemotosRepository.kt`: convierte DTO a modelo y devuelve `Result`.
- `app/src/main/java/com/example/gestiondocumental/data/remote/DocumentosApiService.kt` / `app/src/main/java/com/example/gestiondocumental/data/remote/RedDocumentos.kt`: llamada de red con Retrofit.
- `model/DocumentosRemotosUiState.kt`: `Cargando`, `Datos`, `Error`.
- `navigation/AppNavigation.kt`: ruta `documentos_api` (`Rutas.DOCUMENTOS_API`).

**Comprueba con:** abrir la pantalla con el backend encendido (datos y contador de visibles) y luego apagarlo (mensaje de error y botón **Reintentar**).

La pantalla muestra literalmente `Revisa que la API simulada esté corriendo (python3 tools/mock_api/server.py)`. Ese comando pertenece al mock histórico: **ignóralo durante la defensa**. El servidor vigente es `backend/` (FastAPI) y `tools/mock_api/` es solo contrato de referencia.

## 3. Modificación sencilla en tiempo real

**Qué debes poder decir/hacer.** Localizar el archivo, cambiar **una sola cosa pequeña**, ejecutar su verificación y deshacer el cambio si hace falta (`git diff` y `git restore <archivo>`). No inventes una funcionalidad nueva.

| Cambio pequeño | Archivo real | Verificación |
|---|---|---|
| Ajustar una validación | `app/src/main/java/com/example/limpio_moviles/model/RegistroValidator.kt` | `app/src/test/java/com/example/limpio_moviles/model/RegistroValidatorTest.kt` |
| Cambiar una condición de permisos | `app/src/main/java/com/example/gestiondocumental/model/Permisos.kt` | `app/src/test/java/com/example/gestiondocumental/model/PermisosTest.kt` |
| Ajustar un endpoint | `app/src/main/java/com/example/gestiondocumental/data/remote/ApiConfig.kt` | `app/src/test/java/com/example/gestiondocumental/data/remote/ApiConfigTest.kt` o `api.base.url` en `local.properties` |
| Modificar un dato mostrado | `app/src/main/java/com/example/gestiondocumental/ui/screens/DocumentosRemotosScreen.kt` o `app/src/main/java/com/example/gestiondocumental/data/remote/DocumentoDto.kt` | `app/src/test/java/com/example/gestiondocumental/data/remote/DocumentoDtoTest.kt` |
| Ajustar un estado | `app/src/main/java/com/example/gestiondocumental/model/DocumentosRemotosUiState.kt` | `app/src/test/java/com/example/gestiondocumental/viewmodel/DocumentosRemotosViewModelTest.kt` |
| Modificar una prueba (assert) | `app/src/test/java/com/example/gestiondocumental/viewmodel/DocumentosRemotosViewModelTest.kt` | `./gradlew :app:testDebugUnitTest --console=plain --no-daemon` |
| Cambio pequeño en una función | `app/src/main/java/com/example/gestiondocumental/model/Validadores.kt` | `app/src/test/java/com/example/gestiondocumental/model/ValidadoresTest.kt` |

**Comprueba con:**

```bash
./gradlew :app:testDebugUnitTest --console=plain --no-daemon
```

## 4. Pruebas unitarias JUnit / Mockito

**Qué debes poder decir/hacer.** Para cada prueba, explicar: qué función se prueba, qué entrada se usa, cuál es el resultado esperado, qué comprueba el `assert` y qué significan verde (pasa) y rojo (falla). Menciona casos válidos, inválidos y de borde. Sobre Mockito basta con entender el concepto: un **mock** simula una dependencia para probar una unidad sin depender de la red, la base de datos u otro componente. **No se exige Mockito avanzado.**

**Estado real:** 104/104 pruebas JVM con JUnit 4 (33 de bienestar + 71 de gestión documental), 0 fallos.

**Archivos reales que conviene tener localizados:**

- `app/src/test/java/com/example/gestiondocumental/data/repository/DocumentosRemotosRepositoryTest.kt`: 4 pruebas con `MockWebServer` (simula el servidor HTTP; casos de éxito ordenado, HTTP 500, JSON malformado y categoría inválida).
- `app/src/test/java/com/example/limpio_moviles/data/repository/RegistroRepositoryTest.kt`: DAO falsificado (otra forma de sustituir una dependencia).
- `app/src/test/java/com/example/limpio_moviles/model/RegistroValidatorTest.kt`, `app/src/test/java/com/example/limpio_moviles/model/ResumenCalculatorTest.kt`, `app/src/test/java/com/example/limpio_moviles/data/local/RegistroCsvExporterTest.kt`.
- `app/src/test/java/com/example/gestiondocumental/data/remote/DocumentoDtoTest.kt`, `app/src/test/java/com/example/gestiondocumental/data/remote/ApiConfigTest.kt`, `app/src/test/java/com/example/gestiondocumental/model/PermisosTest.kt`, `app/src/test/java/com/example/gestiondocumental/viewmodel/DocumentosRemotosViewModelTest.kt`.

**Comprueba con:**

```bash
./gradlew :app:testDebugUnitTest --console=plain --no-daemon
```

El informe HTML queda en `app/build/reports/tests/testDebugUnitTest/index.html`.

## 5. APK firmado

**Qué debes poder decir/hacer.** Diferenciar **debug** (para desarrollar, con ▶ Run) de **release** (artefacto firmado que se entrega); explicar qué es la firma digital, el keystore y el alias (`appRelease`), y que la verificación usa el esquema v2. El keystore vive fuera del repositorio y las credenciales están en archivos locales: **no las subas ni las escribas en la documentación**.

**Archivos reales:** `app/build/outputs/apk/release/app-release.apk` y la guía completa [docs/RELEASE_FIRMADA.md](RELEASE_FIRMADA.md).

**Comprueba con:**

```bash
./gradlew :app:assembleRelease
/home/simon/Android/Sdk/build-tools/37.0.0/apksigner verify --verbose --print-certs \
  app/build/outputs/apk/release/app-release.apk
adb install -r app/build/outputs/apk/release/app-release.apk
```

**Salvedad honesta:** en este entorno falta evidencia de instalación y prueba en dispositivo (no hay dispositivo conectado); abre la release desde el launcher cuando tengas uno. Si la versión debug tiene otra firma, puede hacer falta desinstalarla antes (se borran sus datos locales).

> Si `adb` no está en el PATH, usa `/home/simon/Android/Sdk/platform-tools/adb`.

## 6. Git y GitHub

**Qué debes poder decir/hacer.** Cada integrante debe señalar **sus propios commits** y explicar qué aportó, además de reconocer la rama actual y si hay cambios pendientes de subir. Hay commits locales recientes con **push pendiente por credenciales de GitHub**; no pidas ni compartas secretos para resolverlo.

**Comprueba con:**

```bash
git log --oneline -10
git status --short
git show --stat <hash>
git branch -a
```

## 7. Funcionamiento general

**Qué debes poder decir/hacer.** Antes de entrar a la defensa, comprobar que el proyecto abre, Gradle sincroniza, compila, la app ejecuta, la funcionalidad que vas a mostrar funciona, las pruebas corren, tienes el APK firmado disponible y sabes dónde está cada parte del código.

**Checklist previo:**

```bash
./gradlew :app:assembleDebug
./gradlew :app:testDebugUnitTest --console=plain --no-daemon
adb devices   # solo si hay dispositivo o emulador
```

> Si `adb` no está en el PATH, usa `/home/simon/Android/Sdk/platform-tools/adb`.

Además, verifica en la app: recorrido portal → módulos; «Documentos (API)» con datos o error controlado; APK firmado presente.

## Checklist final imprimible

- [ ] 1. Integración externa: explico `GET /documentos`, Base URL + endpoint, JSON → `DocumentoDto`, `ApiService` y Retrofit; compruebo `curl http://localhost:8000/documentos`.
- [ ] 2. Arquitectura y estados: explico Compose → ViewModel → Repository → Retrofit → API y la vuelta por `StateFlow`; reconozco `Cargando`, `Datos` y `Error`.
- [ ] 3. Modificación sencilla: sé cambiar una validación, condición, endpoint, dato, estado, un assert o una función pequeña, y cómo verificarlo y deshacerlo.
- [ ] 4. Pruebas: ejecuto 104/104 con JUnit y explico entrada, resultado esperado, `assert`, verde/rojo y casos válidos/inválidos/borde; entiendo qué es un mock (sin Mockito avanzado).
- [ ] 5. APK firmado: distingo debug de release, conozco keystore/alias `appRelease`/esquema v2, genero y verifico `app/build/outputs/apk/release/app-release.apk` sin publicar secretos.
- [ ] 6. Git y GitHub: identifico y explico mis commits con `git log`, `git status`, `git show` y `git branch`.
- [ ] 7. Funcionamiento general: abre, sincroniza, compila, ejecuta, muestra la funcionalidad, pasan las pruebas y está el APK firmado.

**No intentes incorporar funcionalidades nuevas a última hora.**
