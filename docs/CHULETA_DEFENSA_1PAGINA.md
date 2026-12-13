# 🎯 CHULETA DE DEFENSA — limpio_model (1 página)

## 0) Estado verificado hoy
- `./gradlew assembleDebug` → **BUILD SUCCESSFUL**
- `./gradlew testDebugUnitTest` → **104 pruebas, 0 fallos** (16 clases)
- APK release: `app/build/outputs/apk/release/app-release.apk`

## 1) Rutas clave (decirlas de memoria)
Proyecto Android:
`/home/simon/AndroidStudioProjects/limpio_model`

| Qué | Archivo |
|---|---|
| Entrada app (portal 2 módulos) | `app/src/main/java/com/example/limpio_moviles/MainActivity.kt` → `UnifiedApp()` |
| Pantalla API | `.../gestiondocumental/ui/screens/DocumentosRemotosScreen.kt` |
| ViewModel | `.../gestiondocumental/viewmodel/DocumentosRemotosViewModel.kt` |
| Repository remoto | `.../gestiondocumental/data/repository/DocumentosRemotosRepository.kt` |
| ApiService (Retrofit) | `.../gestiondocumental/data/remote/DocumentosApiService.kt` |
| Retrofit/OkHttp | `.../gestiondocumental/data/remote/RedDocumentos.kt` |
| Base URL / endpoint | `.../gestiondocumental/data/remote/ApiConfig.kt` |
| DTO + `aModelo()` | `.../gestiondocumental/data/remote/DocumentoDto.kt` |
| UiState | `.../gestiondocumental/model/DocumentosRemotosUiState.kt` |
| Room DB | `.../gestiondocumental/data/local/GestionDatabase.kt` |
| DAOs | `.../gestiondocumental/data/local/Daos.kt` |
| Entidades | `.../gestiondocumental/data/local/Entidades.kt` |
| Validaciones | `.../gestiondocumental/model/Validadores.kt` |
| Pruebas JVM | `app/src/test/java/com/example/gestiondocumental/` |

Backend IntelliJ (Spring Boot, H2, puerto 8000):
`/home/simon/Descargas/gestiondocumental-backend`
- Entrada: `src/main/java/com/limpio_moviles/gestiondocumental_backend/GestiondocumentalBackendApplication.java`
- Endpoints: `.../controller/DocumentoController.java` → `GET/POST /documentos`, `GET /documentos/{id}`

## 2) Flujo API (lo preguntan sí o sí)
```
Compose (Screen) → vm.estado (StateFlow) → ViewModel.cargar()
   → Repository.obtenerDocumentos()  (withContext IO)
   → ApiService.obtenerDocumentos()  (@GET "documentos")
   → Retrofit + Gson → GET http://10.0.2.2:8000/documentos
   → List<DocumentoDto>.aModelo() → Result<List<Documento>>
   → StateFlow: Datos / Error  → Compose se recompone
```
Estados = `sealed interface DocumentosRemotosUiState`: **Cargando** (data object) → **Datos(documentos)** → **Error(mensaje)**.

## 3) MVVM en una frase
- **Model**: `Documento`, `Validadores`, `Permisos`, `UiState` (lógica pura).
- **ViewModel**: orquesta, expone `StateFlow`, traduce errores (`IOException`, `HttpException`).
- **Repository**: fuente de datos (API o Room); devuelve DTO→modelo.
- **Screen/Composable**: dibuja y observa con `collectAsStateWithLifecycle()`.
- **Separación**: la UI no conoce Retrofit; el ViewModel no conoce Compose.

## 4) Room (persistencia local)
- `GestionDatabase` versión **2**, 6 entidades; patrón **singleton** con `Room.databaseBuilder`.
- DAOs con `@Query`, `@Insert`, `@Update`; consultas reactivas devuelven `Flow<List<...>>`.
- Migración `MIGRATION_1_2`: `ALTER TABLE documentos ADD COLUMN archivoNombre`, `ALTER TABLE solicitudes ADD COLUMN observacion`.
- Flujo: Room → DAO (Flow) → Repository → ViewModel → Compose.

## 5) Recursos nativos
- `.../gestiondocumental/util/Archivos.kt` (archivos/adjuntos, MIME).
- `.../gestiondocumental/util/NotificacionHelper.kt` (notificaciones).
- Manifest: `INTERNET`, `POST_NOTIFICATIONS`, cámara (`android.hardware.camera`) y `FileProvider`.
- Permisos: pedir → aceptar/rechazar → procesar resultado → reflejar en UI.

## 6) Cómo levantar para la demo (elige UNO)
Backend IntelliJ (recomendado, sin Docker):
```bash
cd /home/simon/Descargas/gestiondocumental-backend
./mvnw spring-boot:run
curl -s http://localhost:8000/documentos
```
App: `./gradlew assembleDebug` y correr en emulador (ya apunta a `http://10.0.2.2:8000/`).
⚠️ NO correr FastAPI y Spring Boot a la vez (ambos usan 8000).

## 7) Modificación en vivo (mapa rápido)
| Piden | Archivo | Cambiar |
|---|---|---|
| Validación | `model/Validadores.kt` | `correoValido()` / `rutValido()` |
| Permiso por rol | `model/Permisos.kt` | comparación de `Rol` |
| Endpoint | `data/remote/ApiConfig.kt` | `ENDPOINT_DOCUMENTOS` |
| Texto en pantalla | `ui/screens/DocumentosRemotosScreen.kt` | título / textos |
| Nuevo estado | `model/DocumentosRemotosUiState.kt` | agregar `data object`/`data class` |
| Dato en backend | Spring `DatosIniciales.java` | agregar objeto semilla |

## 8) Pruebas: qué decir
"Prueba la función X; le paso esta entrada; espero este resultado; el `assert` compara esperado vs real; si falla, la lógica cambió o hay un bug. Un **mock** simula una dependencia (ej. `MockWebServer` simula la API) para probar sin red real."

## 9) APK firmado
`app-release.apk` = **release** (optimizado, firmado con keystore propio); `app-debug.apk` = **debug** (clave genérica).
Keystore: `/home/simon/Descargas/limpio_moviles-release.jks` · alias y claves en `local.properties` (**no mostrar en pantalla**).

## 10) Git
Repo: `/home/simon/AndroidStudioProjects/limpio_model` · remoto `github.com/simcaceres/limpio_model.git`
Para explicar un commit: `git show <hash>` → qué hice, por qué, qué archivos, qué resultado.
