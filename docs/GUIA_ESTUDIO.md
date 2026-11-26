# Guía de estudio de Lemac DataLab (manual para principiantes)

Esta guía explica el proyecto tal como está escrito en el código. Está pensada como **material de traspaso y replicación** para alguien que no sabe nada de Android, Kotlin ni de este repositorio: primero explica lo básico y después entra al detalle técnico.

> **Estado vigente (2026-11-25):** la sincronización de **bienestar** sigue siendo simulada con `FakeLemacApi`, pero la funcionalidad **Documentos en línea** consume un **backend FastAPI + PostgreSQL real** (`backend/`); `tools/mock_api` es el contrato de referencia histórico. Las notas de 2026-11-19 conservan la cifra de aquel momento (105 = 33 + 72); hoy la suite JVM es de **104/104** (33 + 71; `ApiConfigTest` tiene 4). La URL sale de `api.base.url` en `local.properties`: no se edita `ApiConfig.kt`. Ver [BACKEND_FASTAPI_POSTGRES.md](BACKEND_FASTAPI_POSTGRES.md) y [RELEASE_FIRMADA.md](RELEASE_FIRMADA.md).

**Identificadores de trazabilidad (Lemoria / SDD):**
- `project-id`: `136316a2-36dd-43b5-aa80-05b9e97d3f22`
- `prd-id`: `c46eb0c9-d681-40b3-99fb-c2336db498d6`
- `conv-id`: `46c48af9-f33b-4546-a4b0-96393bcf6eeb`
- `task-id` (esta guía): `4ad8e55f-e7bd-46bc-925e-f75f64593621`

> Regla de lectura: **primero identifica la capa, después el archivo, después la responsabilidad**. No hace falta memorizar cada línea, pero sí poder explicar qué hace cada pieza y por qué está separada de las demás.

## 0. Glosario para principiantes

Términos que aparecen en esta guía (y en el proyecto). La primera vez que veas uno en el texto, puedes volver aquí.

| Término | Qué es (explicación sencilla) |
|---|---|
| **Android** | Sistema operativo (el "programa principal") que usan muchos teléfonos y tablets. |
| **Android Studio** | Programa en el PC para crear, compilar y probar apps Android (un IDE: editor + herramientas). |
| **APK** | Archivo instalable de una app Android (como un "paquete" que se instala en el teléfono/emulador). |
| **Kotlin** | Lenguaje de programación moderno que se usa para escribir esta app. |
| **Gradle** | Herramienta que compila el proyecto, descarga librerías y genera el APK (usa los scripts `build.gradle.kts`, `settings.gradle.kts` y el *wrapper* `./gradlew`). |
| **Jetpack Compose** (Compose) | Forma moderna de dibujar la interfaz en Android usando funciones de Kotlin (en vez de archivos XML de pantallas). |
| **Activity** | Punto de entrada de una pantalla/app en Android. Aquí hay una sola: `MainActivity`, que monta toda la interfaz con Compose. |
| **ViewModel** | Componente que guarda el estado de la pantalla y la lógica de presentación; sobrevive a cambios como rotar el teléfono. |
| **Repository** (repositorio) | Capa intermedia que decide de dónde vienen los datos (base local, API, preferencias) y ofrece operaciones simples al ViewModel. |
| **Room** | Librería de Android para guardar datos en una base de datos local (SQLite) de forma más segura y con menos código manual. |
| **DAO** | *Data Access Object* (objeto de acceso a datos): interfaz donde se definen las consultas y operaciones de la base (leer, insertar, actualizar, borrar). |
| **Entity** (entidad) | Clase que representa una tabla/fila en la base de datos Room. |
| **Retrofit** | Librería para hacer llamadas HTTP (peticiones web) a una API de forma declarada en Kotlin. |
| **API / REST / HTTP GET / JSON** | Una **API** es una interfaz para pedir datos a un servicio. **REST** es un estilo común de APIs web. **HTTP GET** es una petición para "leer" datos. **JSON** es el formato de texto usado para enviarlos (listas y objetos con llaves/valores). |
| **Notificación** | Mensaje que el sistema Android muestra al usuario (por ejemplo, un recordatorio). Requiere un canal en Android moderno. |
| **WorkManager** | Librería para programar trabajos diferidos/ periódicos (aquí, el recordatorio diario aproximado). |
| **Siembra de datos** (*seed*) | Insertar datos iniciales de ejemplo en la base de datos la primera vez (o reparar si faltan), para poder probar la app. |
| **Emulador** | Teléfono virtual que corre en tu PC para probar la app sin un dispositivo físico. |
| **`10.0.2.2`** | Dirección especial: desde el **emulador** Android apunta al PC anfitrión. No funciona igual desde el navegador del PC. |
| **localhost / 127.0.0.1** | "Este mismo equipo". Úsalo en el navegador del PC para hablar con un servidor que corre en tu PC. |
| **SAF** (Storage Access Framework) | Selector de documentos del sistema Android: permite guardar/abrir archivos donde el usuario elija sin pedir permisos de almacenamiento. |
| **`<project-id>`** | Identificador del proyecto en Lemoria (ej. `136316a2-...`); se sustituye en los comandos SDD. |
| **`<prd-id>`** | Identificador del PRD/flujo (ej. `c46eb0c9-...`). |
| **`<task-id>`** | Identificador de una tarea del flujo SDD. |
| **`<sha>`** | Hash corto del commit, usado para enlazarlo a una tarea en Lemoria. |

## 0.1 Mapa de carpetas comentado (estructura real)

```text
limpio_model/                         ← Raíz del repositorio (proyecto Android + docs + herramientas)
├── app/                              ← Módulo Android principal (:app). Aquí vive casi todo el código.
│   ├── build.gradle.kts              ← Configuración de compilación del módulo (plugins, SDK, dependencias).
│   └── src/
│       ├── main/                     ← Código y recursos que van dentro de la app instalada.
│       │   ├── AndroidManifest.xml   ← "DNI" de la app: permisos, Activity, Application, providers, tema.
│       │   ├── java/com/example/
│       │   │   ├── limpio_moviles/   ← Módulo BIENESTAR + raíz unificada (portal, Activity, Application).
│       │   │   │   ├── LemacApplication.kt   ← Contenedor de dependencias y siembra al iniciar.
│       │   │   │   ├── MainActivity.kt       ← Única Activity; monta el tema y UnifiedApp().
│       │   │   │   ├── data/local/           ← Room bienestar: base `lemac_datalab.db`, DAO, entidad, CSV.
│       │   │   │   ├── data/remote/          ← API simulada en memoria (FakeLemacApi) para bienestar.
│       │   │   │   ├── data/repository/      ← Repositorios de registros y perfil.
│       │   │   │   ├── model/                ← Modelos, catálogos, validación y cálculo de resumen.
│       │   │   │   ├── navigation/           ← Navegación: `UnifiedApp` (portal) y `AppNavigation` (bienestar).
│       │   │   │   ├── ui/screens/           ← Pantallas Compose (Portal, Onboarding, Home, Registro, etc.).
│       │   │   │   ├── ui/components/        ← Componentes reutilizables (botones, selectores, tarjetas).
│       │   │   │   ├── ui/theme/             ← Colores, tipografía y tema Material 3.
│       │   │   │   ├── util/                 ← Foto, notificaciones, recordatorios, exportación de archivos.
│       │   │   │   └── viewmodel/            ← ViewModel y Factory (estado y lógica de presentación).
│       │   │   └── gestiondocumental/        ← Módulo GESTIÓN DOCUMENTAL RR.HH. (paquete separado).
│       │   │       ├── data/local/           ← Room gestión: `gestion_documental.db`, DAOs, entidades, Sembrador.
│       │   │       ├── data/remote/          ← Cliente REST real (Retrofit): ApiConfig, DTO, ApiService, Red.
│       │   │       ├── data/repository/      ← Repositorios (sesión, documentos, usuarios, auditoría, remotos).
│       │   │       ├── model/                ← Roles, permisos, validadores, flujo, reportes.
│       │   │       ├── navigation/           ← Grafo de navegación del módulo de gestión.
│       │   │       ├── ui/                   ← Pantallas, componentes y tema del módulo de gestión.
│       │   │       ├── util/                 ← Archivos, fechas, notificaciones.
│       │   │       └── viewmodel/            ← ViewModels de sesión, documentos, usuarios, auditoría.
│       │   └── res/                          ← Recursos: textos (`values/strings.xml`), temas, iconos,
│       │                                     ←   y XML de backup/red/paths (`xml/*.xml`).
│       ├── test/java/com/example/            ← Pruebas unitarias JVM (104): `limpio_moviles` + `gestiondocumental`.
│       └── androidTest/java/com/example/     ← Pruebas instrumentadas (9, requieren emulador/adb para correr).
├── docs/                                     ← Documentación del proyecto (guías, notas, informes, ADRs en texto).
│   ├── GUIA_ESTUDIO.md                       ← Esta guía (estudio + traspaso para principiantes).
│   ├── NOTAS_TECNICAS.md                     ← Flujo SDD con Lemoria, ADRs y trazabilidad.
│   ├── DISERTACION.md                        ← Guion de exposición.
│   ├── INTEGRACION.md                        ← Cómo se unificaron los dos módulos.
│   ├── INTEGRACION_API_IT3.md                ← Detalle histórico de la integración REST (IT3).
│   ├── BACKEND_FASTAPI_POSTGRES.md           ← Backend real: endpoints, BD, arranque y red.
│   ├── RELEASE_FIRMADA.md                    ← APK release, firma y checklist Semana 15.
│   └── INFORME_ARQUITECTURA.pdf              ← Informe de arquitectura en PDF (instantánea histórica).
├── backend/                                  ← Backend FastAPI + PostgreSQL (`app/`, `db/`, `tests/`).
├── tools/
│   └── mock_api/                             ← Contrato de referencia histórico: `server.py`, `documentos.json`, README.
├── gradle/                                   ← Versiones y wrapper de Gradle (`libs.versions.toml`, wrapper).
├── build.gradle.kts                          ← Configuración raíz de Gradle.
├── settings.gradle.kts                       ← Nombre del proyecto y módulos incluidos (`:app`).
├── gradlew / gradlew.bat                     ← Scripts para ejecutar Gradle sin instalarlo aparte (wrapper).
└── README.md                                 ← Portada del repositorio y punto de entrada al traspaso.
```

> Importante: hay **un solo módulo Gradle** (`:app`) y **una sola app/Activity** (`MainActivity`), pero dentro conviven dos paquetes/módulos funcionales (bienestar y gestión documental) con **dos bases Room separadas**.

## 0.2 Cómo se recorre una pantalla (paso a paso, de punta a punta)

Ejemplo real: **abrir un ámbito en Bienestar y guardar un registro**. Así viaja un dato por las capas:

1. **UI (Compose)** — `ui/screens/HomeScreen.kt`: el usuario toca una tarjeta de ámbito. La pantalla llama a la navegación (`Rutas.registro(ambito)` definida en `navigation/AppNavigation.kt`).
2. **Navegación** — `AppNavigation.kt` (dentro de `navigation/`) resuelve la ruta `registro/{ambito}` y muestra `ui/screens/RegistroScreen.kt`.
3. **UI → ViewModel** — `RegistroScreen` muestra campos y, al pulsar "Guardar", llama a `viewmodel/RegistroViewModel.guardar()`.
4. **ViewModel (lógica de presentación)** — `RegistroViewModel` valida con `model/RegistroValidator.kt` (reglas puras, sin Android). Si hay errores, actualiza el estado (`RegistroUiState`) y la UI los muestra. Si está bien, crea una entidad.
5. **ViewModel → Repository** — el ViewModel llama a `data/repository/RegistroRepository.guardar(...)` (no habla directo con la base).
6. **Repository → DAO/Room** — el repositorio decide insertar o actualizar y usa `data/local/RegistroDao.kt` sobre la entidad `RegistroEntity.kt`.
7. **Room (base local)** — Room escribe en la base `lemac_datalab.db` (configurada en `data/local/LemacDatabase.kt`). Room expone los datos como `Flow` (flujo reactivo).
8. **Vuelta a la UI** — el `Flow` emite la lista actualizada → el ViewModel la expone como `StateFlow`/estado → Compose se recompone y las pantallas (Historial, Resumen, Home) muestran el nuevo dato automáticamente.

Piensa en capas como una cadena: **Pantalla → ViewModel → Repository → (DAO/Room o API o Preferences) → y de regreso**. La UI nunca toca la base directamente.

## 1. Visión general

Lemac DataLab es una aplicación de autorregistro. La persona elige uno de cuatro ámbitos, completa un formulario breve, guarda el registro y luego puede verlo en un historial, consultar un resumen por ámbito, activar un recordatorio diario y cambiar su alias o foto.

El proyecto es un MVP académico:

- **Bienestar:** no hay backend; la sincronización es simulada con `FakeLemacApi` y los datos no salen del dispositivo salvo exportación CSV local.
- **Documentos:** sí hay backend real FastAPI + PostgreSQL; la pantalla "Documentos en línea" consume `GET /documentos` (ver [BACKEND_FASTAPI_POSTGRES.md](BACKEND_FASTAPI_POSTGRES.md)).
- No hay autenticación ni cuentas en bienestar; gestión documental tiene login local y el backend expone login demo con JWT.
- Los datos de bienestar se guardan localmente con Room y `SharedPreferences`.
- Los registros se pueden exportar a un archivo CSV local mediante el selector de documentos del sistema (SAF); no se sube nada a la nube.
- La app no declaraba el permiso `INTERNET` ni permisos de almacenamiento (antes de IT3). Desde IT3 declara `INTERNET` para `GET /documentos`; hoy apunta al backend real. El cleartext queda restringido a `10.0.2.2`, `localhost` y `127.0.0.1`, más la IP LAN que se añada explícitamente; con HTTPS no hay que ampliar la lista.
- Los textos de la interfaz aclaran que se usan datos ficticios o sintéticos y que la app no es diagnóstico ni tratamiento.

La aplicación tiene una sola `Activity` (`MainActivity`) y toda la interfaz se escribe con Jetpack Compose. La navegación se resuelve con Navigation Compose dentro de un `NavHost`.

> Contexto de la app unificada: el proyecto entrega dos trabajos académicos en un solo APK. Al abrir la app aparece un portal (`PortalScreen`, "Centro de aplicaciones") con las tarjetas **Bienestar — Lemac DataLab** y **Gestión Documental RR.HH.**, más un aviso de datos ficticios. La navegación raíz (`UnifiedApp.kt`) monta este grafo de bienestar (`LemacApp()`, paquete `com.example.limpio_moviles`) o el de gestión documental (`GestionTheme { GestionApp() }`, paquete `com.example.gestiondocumental`), cada uno con su base Room propia (`lemac_datalab.db` y `gestion_documental.db`). Esta guía estudia con detalle el módulo de bienestar; la fusión completa se documenta en [INTEGRACION.md](INTEGRACION.md).

## 2. Arquitectura por capas

El proyecto sigue una separación en capas inspirada en MVVM con un repositorio por fuente de datos. La dependencia va en un solo sentido: la interfaz conoce al ViewModel, el ViewModel conoce a los repositorios y los repositorios conocen las fuentes de datos. Por encima de estas capas, la navegación raíz de la app unificada (`UnifiedApp.kt`) arranca en el portal y decide si se monta `LemacApp()` o el grafo de gestión documental; el diagrama y las capas que siguen describen el módulo de bienestar.

```mermaid
flowchart LR
    subgraph UI["Capa de interfaz"]
        P["Pantallas Compose"]
        C["Componentes reutilizables"]
        T["Tema Material 3"]
    end

    subgraph VM["Capa de presentacion"]
        RVM["RegistroViewModel"]
        STATE["uiState / perfil / registros / resumen"]
    end

    subgraph REPO["Capa de repositorios"]
        RR["RegistroRepository"]
        PR["PerfilRepository"]
    end

    subgraph DATA["Capa de datos"]
        DAO["RegistroDao"]
        ROOM[("Room: lemac_datalab.db")]
        PREFS[("SharedPreferences: perfil_lemac")]
        API["FakeLemacApi"]
        CSV["RegistroCsvExporter"]
        FILE[("Archivo interno: perfil.png")]
    end

    P --> RVM
    C --> P
    T --> P
    RVM --> STATE
    RVM --> RR
    RVM --> PR
    RVM --> CSV
    RR --> DAO
    DAO --> ROOM
    RR --> API
    PR --> PREFS
    RVM --> FILE
    CSV -. "texto CSV" .-> SAF["Selector de documentos (SAF)"]
    API -. "simula 700 ms, no usa red" .-> RR
```


### Explicación de cada capa para principiantes

Si eres nuevo, piensa en la app como un restaurante:

| Capa (en esta app) | Símil | Archivos/rutas reales | Qué hace |
|---|---|---|---|
| **UI / Compose** (pantallas y componentes) | El salón y el menú: lo que el usuario ve y toca | `app/src/main/java/com/example/limpio_moviles/ui/screens/*.kt`, `.../ui/components/*.kt`, `.../ui/theme/*.kt` | Dibuja botones, formularios, listas. No guarda datos ni hace consultas; solo muestra estado y avisa eventos (clics). |
| **ViewModel** | El jefe de sala: coordina pedidos y recuerda el estado | `app/src/main/java/com/example/limpio_moviles/viewmodel/RegistroViewModel.kt` (y su Factory) | Guarda el estado de la pantalla, valida, llama a repositorios y lanza tareas en segundo plano (`viewModelScope`). |
| **Repository** (repositorio) | La despensa organizada: decide de dónde sacar/guardar cada cosa | `app/src/main/java/com/example/limpio_moviles/data/repository/RegistroRepository.kt`, `PerfilRepository.kt` (+ implementación `PerfilRepositorySharedPreferences.kt`) | Ofrece operaciones simples ("guardar registro", "cargar perfil") y oculta si el dato viene de Room, de un archivo o de una API. |
| **Room / DAO / Entity** (base local) | El archivo/caja fuerte del local | `app/src/main/java/com/example/limpio_moviles/data/local/LemacDatabase.kt` (base `lemac_datalab.db`), `RegistroDao.kt` (consultas), `RegistroEntity.kt` (tabla `registros`) | Guarda y lee datos persistentes en el dispositivo con SQLite a través de Room. |
| **Red / Retrofit (backend real de documentos)** | El mensajero que pide datos afuera | Bienestar: `data/remote/LemacApi.kt` / `FakeLemacApi` (simulada en memoria, sin red). Gestión: `app/src/main/java/com/example/gestiondocumental/data/remote/ApiConfig.kt`, `DocumentosApiService.kt` (`@GET("documentos")`), `DocumentoDto.kt`, `RedDocumentos.kt` (Retrofit+Gson+OkHttp) contra el backend FastAPI en `backend/` | Bienestar simula sincronización (700 ms). Gestión consume `GET /documentos` del backend real y muestra Cargando/Datos/Error. |
| **Application** (punto de arranque global) | El encargado que abre el local y prepara todo | `app/src/main/java/com/example/limpio_moviles/LemacApplication.kt` (declarada en `app/src/main/AndroidManifest.xml`) | Crea canales de notificación, bases y repositorios de ambos módulos, y lanza la siembra de datos demo de gestión (en segundo plano, tolerante a fallos). |
| **Notificaciones y recordatorios** | El timbre que avisa al usuario | `app/src/main/java/com/example/limpio_moviles/util/NotificacionHelper.kt`, `RecordatorioScheduler.kt`, `RecordatorioWorker.kt` (y canal creado en `LemacApplication`) | Programan y muestran recordatorios (WorkManager). Texto genérico, sin datos sensibles. |
| **Mock API (contrato histórico)** | Un "servidor de mentira" que se usó en IT3 | `tools/mock_api/server.py` y `tools/mock_api/documentos.json` (ver [tools/mock_api/README.md](../tools/mock_api/README.md)) | Sirvió `GET /documentos` con datos ficticios; hoy el backend real respeta el mismo contrato. No es el backend que debe arrancarse para la app. |

> El módulo de **Gestión Documental** repite el mismo patrón en su propio paquete `com.example.gestiondocumental` con su base `gestion_documental.db` (DAOs/entidades en `data/local`, `Sembrador.kt` para datos demo, repositorios y ViewModels propios).


### Responsabilidad de cada capa

| Capa | Archivos principales | Que hace | Que no deberia hacer |
|---|---|---|---|
| Interfaz (UI) | `ui/screens/*`, `ui/components/*`, `ui/theme/*` | Mostrar estado, capturar eventos del usuario, navegar | Acceder directamente a Room o a `SharedPreferences` |
| Presentacion (ViewModel) | `viewmodel/RegistroViewModel.kt` | Mantener estado, validar el formulario, lanzar corrutinas, coordinar repositorios | Conocer detalles de SQL ni construir pantallas |
| Repositorios | `data/repository/*` | Ofrecer operaciones de negocio y ocultar la fuente de datos | Manejar estado de Compose |
| Datos | `data/local/*`, `data/remote/*`, `util/FotoStorage.kt` | Persistir, consultar, simular red, generar CSV y guardar archivos | Decidir textos o navegacion |

### Inyeccion de dependencias manual

No se usa Hilt, Koin ni Dagger. `LemacApplication` actua como contenedor:

- `database` se crea con `by lazy`.
- `registroRepository` recibe el DAO y una instancia de `FakeLemacApi`.
- `perfilRepository` recibe el `Context`.
- `RegistroViewModelFactory` construye el ViewModel con esas dependencias.

Desde la integracion de los dos modulos, el mismo contenedor expone ademas las dependencias de gestion documental (`gestionDatabase`, `sesionRepository`, `documentoRepository`, `usuarioRepository`, `auditoriaRepository`), tambien con `by lazy`. Esto es suficiente para un MVP y permite explicar con claridad que dependencias necesita cada pieza.

## 3. Arbol de paquetes y tabla de archivos

```text
com.example.limpio_moviles/
├── LemacApplication.kt
├── MainActivity.kt
├── data/
│   ├── local/
│   │   ├── LemacDatabase.kt
│   │   ├── RegistroCsvExporter.kt
│   │   ├── RegistroDao.kt
│   │   └── RegistroEntity.kt
│   ├── remote/
│   │   └── LemacApi.kt
│   └── repository/
│       ├── PerfilRepository.kt
│       ├── PerfilRepositorySharedPreferences.kt
│       └── RegistroRepository.kt
├── model/
│   ├── Ambito.kt
│   ├── Catalogos.kt
│   ├── PerfilUiState.kt
│   ├── RegistroUiState.kt
│   ├── RegistroValidator.kt
│   ├── ResumenAmbito.kt
│   └── ResumenCalculator.kt
├── navigation/
│   ├── AppNavigation.kt
│   └── UnifiedApp.kt
├── ui/
│   ├── components/
│   │   ├── BarraResumen.kt
│   │   ├── BotonExportarCsv.kt
│   │   ├── ColoresAmbito.kt
│   │   ├── SelectorFotoPerfil.kt
│   │   ├── SelectorIntensidad.kt
│   │   └── TarjetaAmbito.kt
│   ├── screens/
│   │   ├── AjustesScreen.kt
│   │   ├── HistorialScreen.kt
│   │   ├── HomeScreen.kt
│   │   ├── OnboardingScreen.kt
│   │   ├── PortalScreen.kt
│   │   ├── RegistroScreen.kt
│   │   └── ResumenScreen.kt
│   ├── theme/
│   │   ├── Color.kt
│   │   ├── Theme.kt
│   │   └── Type.kt
│   └── util/
│       └── Formato.kt
├── util/
│   ├── ExportadorArchivo.kt
│   ├── FotoPerfilStorage.kt
│   ├── FotoStorage.kt
│   ├── NotificacionHelper.kt
│   ├── RecordatorioProgramador.kt
│   ├── RecordatorioScheduler.kt
│   └── RecordatorioWorker.kt
└── viewmodel/
    └── RegistroViewModel.kt
```

### Tabla archivo por archivo

| Archivo | Responsabilidad | Ideas clave |
|---|---|---|
| `LemacApplication.kt` | Contenedor dual de la app unificada | Crea las bases y los repositorios de los dos modulos, los dos canales de notificacion y siembra los datos demo de gestion en `Dispatchers.IO`. Desde el hardening usa `CoroutineExceptionHandler` + `runCatching`, re-lanza cancelaciones y expone `ultimoErrorSiembra`; es el contenedor manual de dependencias. |
| `MainActivity.kt` | Unica Activity | Aplica `LemacTheme` y monta `UnifiedApp()` (navegacion raiz con portal) con `setContent`. |
| `data/local/RegistroEntity.kt` | Entidad Room de la tabla `registros` | Define columnas, clave primaria autoincremental y valores por defecto. |
| `data/local/RegistroDao.kt` | Interfaz de acceso a datos | Consultas `Flow` para observar, `suspend` para obtener (`obtenerPorId`, `obtenerTodos`, `obtenerPendientes`), insertar, actualizar, eliminar y marcar sincronizados. |
| `data/local/LemacDatabase.kt` | Base de datos Room | Version 1, una entidad, singleton con `@Volatile` y `synchronized`. |
| `data/local/RegistroCsvExporter.kt` | Generador de CSV puro | Recibe `List<RegistroEntity>` y produce texto UTF-8 con BOM, cabecera exacta, CRLF, escapado RFC 4180 y `nombreArchivo()`. No conoce Android ni el sistema de archivos. |
| `data/remote/LemacApi.kt` | Contrato de sincronizacion y simulacion | `LemacApi` define `sincronizar`; `FakeLemacApi` espera 700 ms y devuelve exito. |
| `data/repository/RegistroRepository.kt` | Repositorio de registros | Expone `Flow`, decide insertar o actualizar de forma explicita (sin upsert `REPLACE`), obtiene todos (`obtenerTodos`), elimina, sincroniza y carga datos demo de forma atomica. |
| `data/repository/PerfilRepository.kt` | Contrato del perfil (interfaz) | Define las operaciones de alias, foto y recordatorio sin depender de Android. |
| `data/repository/PerfilRepositorySharedPreferences.kt` | Implementación con SharedPreferences | Persiste alias, ruta de foto y recordatorio en `perfil_lemac` usando `apply()`. |
| `model/Ambito.kt` | Enumeracion de los cuatro ambitos | Cada valor tiene `etiqueta` y `descripcion`; `desdeNombre` convierte texto a enum con valor por defecto. |
| `model/Catalogos.kt` | Catalogos dependientes del ambito | Tipos disponibles, rango de intensidad, etiquetas de contexto y estrategia. |
| `model/RegistroUiState.kt` | Estado del formulario | Campos del registro, errores por clave, estado de carga, mensaje y bandera de exito. |
| `model/PerfilUiState.kt` | Estado del perfil | Alias, ruta de la foto y si el recordatorio esta activo. |
| `model/RegistroValidator.kt` | Validacion del formulario | Devuelve un `Map<String, String>` con errores; no conoce la UI. |
| `model/ResumenAmbito.kt` | Resultado del resumen por ambito | Cantidad, promedio de intensidad y ultima fecha. |
| `model/ResumenCalculator.kt` | Calculo del resumen | Recorre los cuatro ambitos y calcula sobre la lista de registros. |
| `navigation/AppNavigation.kt` | Rutas, `NavHost` y creacion del ViewModel | Define `Rutas`, decide el destino inicial y conecta pantallas con callbacks. |
| `navigation/UnifiedApp.kt` | Navegacion raiz de la app unificada | `NavHost` que arranca en el portal y monta `LemacApp()` (bienestar) o `GestionTheme { GestionApp() }` (gestion). |
| `viewmodel/RegistroViewModel.kt` | Estado y logica de presentacion | Mantiene formulario y perfil, expone `StateFlow`, valida, guarda, elimina, sincroniza, exporta CSV (`nombreArchivoCsv`, `exportarCsv`) y programa recordatorios. |
| `ui/screens/OnboardingScreen.kt` | Primera pantalla | Alias, aviso de privacidad, foto opcional y boton para comenzar. |
| `ui/screens/HomeScreen.kt` | Pantalla principal | Saludo, foto, accesos rapidos, tarjetas de ambito y carga de datos demo cuando no hay registros. |
| `ui/screens/RegistroScreen.kt` | Formulario de registro | Chips de tipo, selector de intensidad, campos, validacion visible, guardado y confirmacion. |
| `ui/screens/HistorialScreen.kt` | Lista de registros | Filtro por ambito, tarjetas, editar, eliminar con dialogo y estado vacio. |
| `ui/screens/ResumenScreen.kt` | Resumen estadistico | Total, promedio y actividad por ambito, mas accion principal de exportacion CSV. |
| `ui/screens/AjustesScreen.kt` | Configuracion | Alias, foto, recordatorio, exportacion CSV, sincronizacion simulada, datos demo, borrado total y aviso de privacidad. |
| `ui/screens/PortalScreen.kt` | Portal de la app unificada | Dos tarjetas (Bienestar — Lemac DataLab y Gestión Documental RR.HH.), aviso de datos ficticios y accesos con `contentDescription`; enruta a cada modulo sin mezclarlos. |
| `ui/components/TarjetaAmbito.kt` | Tarjeta de ambito en Home | Icono, color, descripcion y ultimo registro; recibe un callback. |
| `ui/components/BarraResumen.kt` | Barra de actividad | Calcula la fraccion respecto del maximo y anima el ancho. |
| `ui/components/BotonExportarCsv.kt` | Boton de exportacion | Lanza `ActivityResultContracts.CreateDocument("text/csv")` (SAF), pasa el nombre sugerido y llama a `viewModel.exportarCsv(uri)`; se deshabilita mientras `cargando` es true o si no hay registros. |
| `ui/components/SelectorIntensidad.kt` | Slider de intensidad | Recibe valor, rango y error; muestra extremos bajo y alto. |
| `ui/components/SelectorFotoPerfil.kt` | Captura de foto | Contrato custom `TomarFotoConUri` (`ACTION_IMAGE_CAPTURE` + `EXTRA_OUTPUT` + `FileProvider` + `ClipData`), sin permiso `CAMERA`; decodifica con EXIF en `Dispatchers.IO`; comparte comportamiento entre pantallas. |
| `ui/components/ColoresAmbito.kt` | Identidad visual | Funciones `colorAmbito` e `iconoAmbito` con `when` exhaustivo. |
| `ui/util/Formato.kt` | Formato de fecha | `dd/MM/yyyy HH:mm` con `Locale.getDefault()`. |
| `util/FotoStorage.kt` | Archivo de foto | Temporal en `cacheDir/fotos` con limpieza de 24 h, `FileProvider` para compartirlo, decodificacion en dos pasos con `inSampleSize` (max. 1024 px por lado), correccion de orientacion EXIF y guardado atomico de `perfil.png` en `filesDir`. |
| `util/NotificacionHelper.kt` | Notificaciones | Crea el canal, verifica permiso y publica una notificacion generica. |
| `util/RecordatorioScheduler.kt` | Programacion diaria | Usa WorkManager con trabajo periodico unico y retraso inicial hasta las 20:00. |
| `util/RecordatorioWorker.kt` | Ejecucion del recordatorio | `doWork` llama a `NotificacionHelper.mostrar` y devuelve exito. |
| `ui/theme/Color.kt` | Paleta | Colores calmados de Lemac. |
| `ui/theme/Theme.kt` | Tema Material 3 | Esquemas claro y oscuro; no usa color dinamico. |
| `ui/theme/Type.kt` | Tipografia | `Typography()` por defecto de Material 3. |
| `app/src/test/.../RegistroValidatorTest.kt` | Pruebas del validador | 9 casos: tipo, rangos, campos obligatorios y limite de nota. |
| `app/src/test/.../ResumenCalculatorTest.kt` | Pruebas del resumen | 4 casos: lista vacia, promedios, ultima fecha y ambito sin datos. |
| `app/src/test/.../data/local/RegistroCsvExporterTest.kt` | Pruebas del generador CSV | 6 casos: BOM y cabecera, fila completa, escapado RFC 4180, lista vacia, nombre de archivo y CRLF. |

## 4. Componentes explicados

### 4.1 Modelo y reglas de negocio

#### `Ambito`

Es un `enum class` con cuatro valores:

| Valor | Etiqueta | Descripcion |
|---|---|---|
| `NEURODESARROLLO` | Neurodesarrollo | Rutinas, tareas y autorregulación |
| `DBT` | Habilidades DBT | Mindfulness, tolerancia, regulación e interpersonal |
| `ANIMO` | Estado de ánimo | Check-in de emoción e intensidad |
| `ADICCIONES` | Adicciones | Impulsos, desencadenantes y acciones protectoras |

`Ambito.desdeNombre(nombre)` busca el valor cuyo `name` coincide y, si no lo encuentra, devuelve `NEURODESARROLLO`. Eso evita excepciones al reconstruir un ambito desde una ruta o desde la base de datos.

#### `Catalogos`

Centraliza lo que cambia segun el ambito:

- `tipos(ambito)`: lista de tipos que se muestran como chips.
- `rangoIntensidad(ambito)`: `0..10` para adicciones y `1..5` para el resto.
- `etiquetaContexto(ambito)`: texto del campo de contexto.
- `etiquetaEstrategia(ambito)`: texto del campo de estrategia.
- `etiquetaNota(ambito)`: siempre "Nota opcional (max. 200 caracteres)".

La ventaja de tenerlo en un objeto es que la UI y el validador consultan la misma fuente. Si se agrega un ambito nuevo, el compilador obliga a completar los `when`.

#### `RegistroUiState`

Es un `data class` inmutable que representa el formulario:

```kotlin
data class RegistroUiState(
    val ambito: Ambito = Ambito.NEURODESARROLLO,
    val tipo: String = "",
    val intensidad: Int = 3,
    val contexto: String = "",
    val estrategia: String = "",
    val nota: String = "",
    val estadoObjetivo: String = "",
    val editandoId: Int? = null,
    val errores: Map<String, String> = emptyMap(),
    val guardadoExitoso: Boolean = false,
    val cargando: Boolean = false,
    val mensaje: String? = null
)
```

Puntos para explicar:

- `editandoId == null` significa registro nuevo; si tiene valor, se esta editando.
- `errores` usa claves como `"tipo"`, `"intensidad"`, `"contexto"`, `"estrategia"` y `"nota"`.
- `guardadoExitoso` dispara la confirmacion y la vuelta atras.
- `cargando` deshabilita el boton de guardar.
- `mensaje` se usa para avisos breves.

#### `PerfilUiState`

Representa el perfil local:

```kotlin
data class PerfilUiState(
    val alias: String = "",
    val fotoPath: String? = null,
    val recordatorioActivo: Boolean = false
)
```

No guarda la imagen en si: guarda la ruta del archivo. El `Bitmap` vivo esta aparte, en `RegistroViewModel.fotoPerfil`, porque es un objeto pesado que no conviene serializar en el estado.

#### `ResumenAmbito`

```kotlin
data class ResumenAmbito(
    val ambito: Ambito,
    val cantidad: Int,
    val promedioIntensidad: Double,
    val ultimaFecha: Long?
)
```

Es la salida del calculo: cuantos registros hay, que promedio de intensidad tienen y cual fue la ultima marca de tiempo. `ultimaFecha` es nullable porque un ambito puede no tener registros.

#### `RegistroValidator`

Es un objeto sin dependencias de Android. Recibe `RegistroUiState` y devuelve un mapa de errores. Reglas exactas:

1. `tipo` no puede estar en blanco.
2. `intensidad` debe pertenecer al rango del ambito.
3. En `ADICCIONES`, `contexto` no puede estar en blanco.
4. En `DBT`, `estrategia` no puede estar en blanco.
5. En `NEURODESARROLLO`, `estrategia` no puede estar en blanco.
6. `nota` no puede superar 200 caracteres.

No valida `estadoObjetivo` porque es opcional. Tampoco valida un minimo de contexto o estrategia en los ambitos donde son opcionales.

#### `ResumenCalculator`

Recorre `Ambito.entries` y, para cada ambito, filtra los registros cuyo `ambito` coincide con `ambito.name`. Calcula:

- `cantidad`: tamano de la lista filtrada.
- `promedioIntensidad`: suma de intensidades dividida entre la cantidad; `0.0` si no hay registros.
- `ultimaFecha`: maximo de `fechaHora`; `null` si no hay registros.

Es una funcion pura: no toca base de datos ni Android, por eso se puede probar con JUnit sin emulador.

### 4.2 Capa de datos

#### `RegistroEntity`

Es la tabla `registros`. Columnas:

| Columna | Tipo | Uso |
|---|---|---|
| `id` | `Int` | Clave primaria autoincremental; `0` significa "nuevo" |
| `usuarioAlias` | `String` | Alias del perfil al momento de guardar |
| `ambito` | `String` | Nombre del enum, por ejemplo `"DBT"` |
| `tipo` | `String` | Tipo elegido del catalogo |
| `intensidad` | `Int` | Valor dentro del rango del ambito |
| `contexto` | `String` | Situacion o desencadenante |
| `estrategia` | `String` | Habilidad o accion protectora |
| `nota` | `String` | Texto libre, maximo 200 |
| `estadoObjetivo` | `String` | Solo se usa en adicciones |
| `fechaHora` | `Long` | Marca de tiempo en milisegundos |
| `sincronizado` | `Boolean` | Indica si ya se marco como sincronizado |

Room convierte automaticamente entre `Boolean` y columna SQLite. No hay relaciones con otras tablas.

#### `RegistroDao`

Es una interfaz anotada con `@Dao`. Metodos:

| Metodo | Tipo | Consulta |
|---|---|---|
| `observarTodos()` | `Flow<List<RegistroEntity>>` | Todos, ordenados por `fechaHora DESC` |
| `observarPorAmbito(ambito)` | `Flow<List<RegistroEntity>>` | Filtrados por ambito, ordenados por fecha |
| `obtenerPorId(id)` | `suspend` | Un registro por id |
| `obtenerTodos()` | `suspend` | Todos, ordenados por `fechaHora DESC`; se usa para exportar |
| `obtenerPendientes()` | `suspend` | Los que tienen `sincronizado = 0` |
| `insertar(registro)` | `suspend` | Devuelve el id generado |
| `actualizar(registro)` | `suspend` | Actualiza la fila completa |
| `eliminar(registro)` | `suspend` | Borra por entidad |
| `marcarSincronizados(ids)` | `suspend` | `UPDATE ... WHERE id IN (:ids)` |
| `eliminarTodos()` | `suspend` | `DELETE FROM registros` |

La clave tecnica es que las consultas de lectura reactiva devuelven `Flow`. Room emite una nueva lista cada vez que cambia la tabla, sin que el ViewModel tenga que refrescar manualmente.

#### `LemacDatabase`

Base de datos Room:

- Entidad: `RegistroEntity`.
- Version: `1`.
- `exportSchema = false`.
- Nombre del archivo: `lemac_datalab.db`.
- Singleton con `INSTANCE`, `@Volatile`, `synchronized` y `Room.databaseBuilder`.
- Usa `fallbackToDestructiveMigration()`.

`fallbackToDestructiveMigration()` significa que si cambia la version sin migracion, Room borra y recrea la base. Es aceptable en un MVP, pero en produccion se deben escribir migraciones para no perder datos.

#### `LemacApi` y `FakeLemacApi`

`LemacApi` es una interfaz con un solo metodo:

```kotlin
suspend fun sincronizar(registros: List<RegistroEntity>): Result<Unit>
```

`FakeLemacApi` implementa ese contrato: espera 700 ms con `delay(700)` y devuelve `Result.success(Unit)`. No envia nada por la red, no usa Retrofit ni OkHttp y no necesita el permiso `INTERNET` (antes de IT3). Desde IT3 el módulo de gestión documental sí usa Retrofit/OkHttp contra `GET /documentos`; ver [INTEGRACION_API_IT3.md](INTEGRACION_API_IT3.md).

Para la defensa conviene decir: "La interfaz permite sustituir la simulacion por una implementacion real sin cambiar el repositorio ni el ViewModel". Es un ejemplo de inversion de dependencias aplicada de forma sencilla.

#### `RegistroRepository`

Es la fachada de los registros. Recibe `RegistroDao` y `LemacApi` (por defecto `FakeLemacApi()`).

- `registros`: expone el `Flow` del DAO.
- `observarPorAmbito(ambito)`: delega la consulta filtrada. La UI actual no la usa, pero queda disponible.
- `guardar(registro)`: si `id == 0` inserta; si no, actualiza. Son operaciones explicitas (`insert`/`update`), no un upsert con `OnConflictStrategy.REPLACE`: un update que afecta cero filas devuelve `false` y nunca resucita un registro borrado.
- `eliminar(registro)`: borra la entidad.
- `obtener(id)`: busca por id.
- `obtenerTodos()`: devuelve todos los registros ordenados por fecha descendente; es la fuente de la exportacion CSV.
- `eliminarTodos()`: borra toda la tabla.
- `sincronizar()`: obtiene pendientes; si no hay, devuelve `0`; si hay, llama a la API, marca los ids como sincronizados y devuelve la cantidad.
- `cargarDemo(alias)`: delega en `dao.insertarDemoSiVacio`, un metodo `@Transaction` (atomico: verificar e insertar ocurren sin ventana para una carrera). Si la base esta vacia inserta cuatro registros de ejemplo y devuelve `true`; si ya hay registros devuelve `false` sin insertar nada.

El repositorio es el lugar donde vive la decision "insertar o actualizar" y la coordinacion entre Room y la API.

#### `PerfilRepository`

`PerfilRepository` es la **interfaz** que define el contrato del perfil. Su implementación es `PerfilRepositorySharedPreferences`, que usa `SharedPreferences` con nombre `perfil_lemac` y es la que inyecta `LemacApplication`. Claves:

- `alias`
- `foto_path`
- `recordatorio_activo`

Metodos: `cargarAlias`, `guardarAlias`, `cargarFotoPath`, `guardarFotoPath`, `cargarRecordatorio`, `guardarRecordatorio`. Todas las escrituras usan `apply()`, que es asincrono y no bloquea la interfaz.

### 4.3 ViewModel

#### `RegistroViewModel`

Es un `ViewModel` normal (ya no extiende `AndroidViewModel`). Recibe por constructor `RegistroRepository`, la interfaz `PerfilRepository`, las interfaces de efectos `FotoPerfilStorage`, `RecordatorioProgramador` y `ExportadorArchivo`, y un reloj inyectable `clock: () -> Long = System::currentTimeMillis`. Las implementaciones Android de esos efectos se inyectan desde la Factory; asi el ViewModel se puede probar en la JVM sin `Robolectric`.

Estado que expone:

| Propiedad | Tipo | Proposito |
|---|---|---|
| `uiState` | `mutableStateOf(RegistroUiState())` | Formulario y mensajes |
| `perfil` | `mutableStateOf(PerfilUiState())` | Alias, foto y recordatorio |
| `fotoPerfil` | `mutableStateOf<Bitmap?>(null)` | Imagen ya decodificada para Compose |
| `registros` | `StateFlow<List<RegistroEntity>>` | Lista reactiva de Room |
| `resumen` | `StateFlow<List<ResumenAmbito>>` | Resumen derivado de los registros |

En el `init`:

1. Lee alias, ruta de foto y estado del recordatorio desde `PerfilRepository`.
2. Construye `PerfilUiState`.
3. Carga el `Bitmap` desde la ruta con `FotoPerfilStorage.cargar` (la implementación Android delega en `FotoStorage.cargar`).

Metodos importantes:

- `guardarAlias(alias)`: recorta espacios, actualiza estado y guarda en preferencias.
- `actualizarFoto(bitmap)`: guarda el PNG, actualiza `fotoPerfil` y la ruta en preferencias.
- `activarRecordatorio(activo)`: guarda la preferencia y programa o cancela el trabajo.
- `prepararFormulario(ambito, id)`: deja el formulario listo; si hay id, carga el registro.
- `cambiarAmbito(ambito)`: reinicia tipo, ajusta intensidad al primer valor del rango y limpia errores.
- `actualizarTipo/Intensidad/Contexto/Estrategia/Nota/EstadoObjetivo`: actualizan un campo y eliminan el error correspondiente.
- `guardar()`: valida, construye la entidad (conservando la `fechaHora` original si se edita) y llama al repositorio.
- `eliminar(registro)`: borra y publica un mensaje.
- `sincronizar()`: llama al repositorio y publica cuantos registros proceso.
- `nombreArchivoCsv()`: devuelve `RegistroCsvExporter.nombreArchivo()`, por ejemplo `lemac_datalab_20261104_233000.csv`.
- `exportarCsv(uri)`: lee todos los registros, genera el CSV con `RegistroCsvExporter.generar`, lo escribe en el `uri` mediante `ExportadorArchivo.escribir` (la implementación Android usa `contentResolver.openOutputStream` dentro de `Dispatchers.IO`) y publica un mensaje de exito, lista vacia o fallo.
- `cargarDemo()`: inserta datos de ejemplo solo si la base esta vacia; si ya hay registros, avisa que no se duplicaron.
- `borrarTodos()`: elimina todos los registros.
- `limpiarMensaje()`, `limpiarFormulario()`, `mostrarMensaje()`: utilidades de estado.

Detalle importante de `guardar()`: la fecha y la bandera de sincronizacion tienen una semantica distinta segun el caso.

- **Al crear** (`editandoId == null`): la entidad se construye con `fechaHora = clock()`; en produccion el reloj por defecto es `System.currentTimeMillis()` y en los tests se inyecta un valor fijo.
- **Al editar** (`editandoId != null`): antes de construir la entidad se relee el registro con `obtener(editandoId)` y se conserva su `fechaHora` original (`existente?.fechaHora ?: ahora`). Por eso editar no reordena el historial (el DAO ordena por `fechaHora DESC`) ni altera la ultima fecha del resumen (`ResumenCalculator.ultimaFecha` es el maximo de `fechaHora`).
- **En ambos casos** la entidad se guarda con `sincronizado = false`: un registro editado vuelve a la cola de pendientes y se reenvia en la sincronizacion simulada.
- **Si el registro a editar ya no existe** (por ejemplo, se borro en otra pantalla antes de guardar), `guardar()` no crea nada: muestra el mensaje "No se encontró el registro que intentas editar" y termina ahi.

#### `RegistroViewModelFactory`

Implementa `ViewModelProvider.Factory`. Verifica que la clase solicitada sea `RegistroViewModel` y la construye con `RegistroRepository`, `PerfilRepository` y las implementaciones Android de los efectos (`FotoPerfilStorageAndroid`, `RecordatorioProgramadorAndroid`, `ExportadorArchivoAndroid`), ademas de la `Application` para crearlas. Si recibe otra clase, lanza `IllegalArgumentException`.

Se usa porque el ViewModel tiene parametros en el constructor y `viewModel()` no puede crearlo por defecto.

### 4.4 Aplicacion y navegacion

#### `LemacApplication`

Es la clase declarada en `android:name` del manifiesto y, desde la integracion, es el **contenedor dual** de la app unificada. En `onCreate()` crea los **dos canales de notificacion** (el de recordatorios de bienestar y el propio del modulo de gestion documental) y lanza la siembra de datos demo de gestion (`Sembrador.sembrarSiVacio(gestionDatabase)`) en un `CoroutineScope(SupervisorJob() + Dispatchers.IO + manejadorErrores)`, sin bloquear el arranque. Expone de forma perezosa:

- De bienestar: `database`, `registroRepository`, `perfilRepository`.
- De gestion documental: `gestionDatabase`, `sesionRepository`, `documentoRepository`, `usuarioRepository`, `auditoriaRepository`, `documentosRemotosRepository`.

Sigue siendo el punto donde se ve la inyeccion manual de dependencias; ahora para los dos modulos.

**Hardening del arranque (19 de noviembre de 2026).** El `CoroutineExceptionHandler` guarda el ultimo error no controlado en `@Volatile var ultimoErrorSiembra` y lo envia a `Log.e`. La corrutina de siembra usa:

```kotlin
alcance.launch {
    runCatching { Sembrador.sembrarSiVacio(gestionDatabase) }
        .onFailure { error ->
            if (error is CancellationException) throw error
            ultimoErrorSiembra = error
            Log.e(TAG, "No se pudo completar la siembra de datos de demostración", error)
        }
}
```

La cancelacion se re-lanza para no convertirla en un error silencioso; cualquier otro fallo queda registrado y **la aplicacion no se cierra** (ADRs `abaccc4f` y `ab094bb8`). `Sembrador` es transaccional y convergente: envuelve todo en `withTransaction`, inserta solo las filas que faltan (documentos por titulo, versiones por numero, solicitud por titulo+solicitante), usa los **ids reales** de los documentos para las versiones y solo escribe la auditoria `SEED` si la tabla de documentos estaba vacia al empezar (ADRs `30e5e778` y `e32848b6`). El detalle y el diagrama del flujo de login estan en el README, seccion [Hardening de gestion documental y arranque](../README.md#hardening-de-gestion-documental-y-arranque).

#### `MainActivity`

Extiende `ComponentActivity`. En `onCreate` llama a `setContent` y monta:

```kotlin
LemacTheme {
    UnifiedApp()
}
```

`UnifiedApp()` es la navegacion raiz de la app unificada: un `NavHost` que arranca en el portal (`PortalScreen`, "Centro de aplicaciones") y monta `LemacApp()` para bienestar o `GestionTheme { GestionApp() }` para gestion documental. El grafo interno de bienestar (`LemacApp`) es el que estudia el resto de esta guia. No hay fragments, ni multiples activities, ni XML de layout.

#### `AppNavigation` y `Rutas`

`Rutas` define las cadenas de navegacion:

| Constante | Valor |
|---|---|
| `ONBOARDING` | `"onboarding"` |
| `HOME` | `"home"` |
| `HISTORIAL` | `"historial"` |
| `RESUMEN` | `"resumen"` |
| `AJUSTES` | `"ajustes"` |
| `REGISTRO_PATRON` | `"registro/{ambito}?id={id}"` |

La funcion `Rutas.registro(ambito, id)` arma la ruta concreta, por ejemplo `registro/DBT?id=-1` para un registro nuevo o `registro/ANIMO?id=7` para editar.

`LemacApp()`:

1. Obtiene el `Context` y lo castea a `LemacApplication`.
2. Crea una sola vez la `RegistroViewModelFactory` con `remember`.
3. Obtiene el ViewModel con `viewModel(factory = factory)`.
4. Crea el `NavHost`.
5. Decide el destino inicial: `ONBOARDING` si `perfil.alias` esta en blanco; `HOME` si ya hay alias.

El ViewModel se crea en `LemacApp`, no dentro de cada destino. Por eso **todas las pantallas comparten la misma instancia** y el estado sobrevive a la navegacion. Es una decision util para un MVP, aunque tambien implica que `uiState` es compartido y cada pantalla debe preparar el formulario cuando corresponde.

### 4.5 Pantallas

#### `OnboardingScreen`

Objetivo: presentar la app, pedir alias, aceptar el aviso de privacidad y permitir una foto opcional.

- Estado local con `rememberSaveable`: `alias`, `aceptaPrivacidad`, `errorAlias`.
- Valida que el alias tenga al menos 3 caracteres.
- El boton "Comenzar" se habilita solo si el alias es valido y el checkbox esta marcado.
- Muestra los cuatro ambitos con su icono, color y descripcion.
- Usa `SelectorFotoPerfil`; la foto es opcional.
- Al confirmar: `viewModel.guardarAlias(alias)` y `onFinalizar()`.
- La navegacion hace `popUpTo(ONBOARDING) { inclusive = true }` para que no se pueda volver con el boton atras al onboarding.

No guarda nada hasta pulsar "Comenzar". Si la persona cierra la app antes, el alias no queda persistido (aunque una foto capturada si se guarda en disco y en preferencias).

#### `HomeScreen`

Objetivo: punto central de navegacion.

- Saludo con alias y foto, o icono de persona si no hay foto.
- Tres accesos rapidos: Historial, Resumen, Ajustes.
- Una `TarjetaAmbito` por cada `Ambito.entries`.
- Para cada tarjeta busca el primer registro de ese ambito en la lista ordenada por fecha descendente. Ese es el "ultimo registro".
- Si no hay registros, muestra una tarjeta con el boton "Cargar datos de ejemplo".
- Usa `collectAsStateWithLifecycle` para la lista.
- Muestra mensajes del ViewModel con `Snackbar`.

#### `RegistroScreen`

Objetivo: crear o editar un registro.

- Recibe `ambito` e `id` desde la ruta.
- `LaunchedEffect(ambito, id)` llama a `prepararFormulario`.
- `LaunchedEffect(Unit)` limpia mensajes viejos al entrar.
- Muestra chips con `Catalogos.tipos(ambito)`.
- Muestra `SelectorIntensidad` con el rango del ambito.
- Campos de contexto y estrategia con etiquetas dinamicas.
- El campo "Estado del objetivo" solo aparece en `ADICCIONES`.
- La nota se corta en 200 caracteres desde `onValueChange`, ademas de la validacion del modelo.
- Los errores se muestran debajo de cada campo o seccion.
- Al guardar correctamente, muestra una tarjeta de confirmacion, espera 900 ms, limpia el formulario y vuelve atras.
- Si `cargando` es true, el boton se deshabilita y muestra "Guardando...".

#### `HistorialScreen`

Objetivo: listar, filtrar, editar y eliminar.

- `filtro` es estado local (`Ambito?`); `null` significa "Todos".
- `filtrados` se calcula con `remember(registros, filtro)`.
- Si no hay resultados, distingue entre "no hay ningun registro" y "no hay registros en este ambito".
- Cada registro se muestra en `TarjetaRegistro` con color e icono del ambito, fecha formateada, intensidad, tipo y campos opcionales.
- "Editar" llama a `onEditar(registro)`, que navega al formulario con el id.
- "Eliminar" abre un `AlertDialog`; solo al confirmar llama a `viewModel.eliminar`.
- Los mensajes se muestran con `Toast`.

#### `ResumenScreen`

Objetivo: mostrar estadisticas simples.

- Tarjeta superior con el total de registros.
- Una tarjeta por ambito con cantidad, promedio y ultima fecha.
- `maximo` es la mayor cantidad entre los cuatro ambitos; se usa para escalar las barras.
- `BarraResumen` recibe cantidad, promedio, maximo y color.
- Boton principal **Exportar datos (CSV)** (`BotonExportarCsv` con `primario = true`); abre el selector del sistema y exporta los registros locales.
- Nota al pie: los promedios se calculan sobre los registros guardados en el dispositivo y el CSV se exporta localmente, sin enviar datos a Internet.
- La sincronizacion simulada sigue disponible en Ajustes; ya no es la accion principal de esta pantalla.

#### `AjustesScreen`

Objetivo: configurar perfil, recordatorios y datos.

Secciones:

1. **Perfil**: editar alias con minimo 3 caracteres, guardar y cambiar foto.
2. **Recordatorios**: interruptor de recordatorio diario a las 20:00. Antes de activar verifica `POST_NOTIFICATIONS`.
3. **Datos**: exportar a CSV, sincronizar (simulado), cargar datos de ejemplo y borrar todos los registros con dialogo de confirmacion. La exportacion usa `BotonExportarCsv` y un texto aclara que el archivo se guarda en el dispositivo y no se envia a Internet.
4. **Privacidad**: texto que recuerda que es un MVP con datos ficticios, que no es diagnostico y que la informacion se guarda en el dispositivo.

La foto usa el mismo `SelectorFotoPerfil` que Onboarding. El alias se guarda solo al pulsar "Guardar alias".

### 4.6 Componentes reutilizables

#### `TarjetaAmbito`

Tarjeta clickeable de Home. Recibe `ambito`, `ultimoRegistro` y `onClick`. Usa `colorAmbito` e `iconoAmbito`, muestra la descripcion y una linea con el ultimo tipo y fecha, o "Sin registros". El `clickable` tiene `role = Role.Button` para accesibilidad.

#### `BarraResumen`

Muestra una barra horizontal animada. La fraccion es `cantidad / maximo`, acotada entre 0 y 1. Si `maximo <= 0`, la fraccion es 0 para evitar division por cero. Usa `animateFloatAsState` y agrega una descripcion semantica con cantidad y promedio.

#### `BotonExportarCsv`

Envuelve el flujo de exportacion en un boton reutilizable. Crea un launcher con `ActivityResultContracts.CreateDocument("text/csv")`, que abre el selector de documentos del sistema (SAF). Al pulsar, llama a `launcher.launch(viewModel.nombreArchivoCsv())`; el sistema muestra el nombre sugerido y deja elegir carpeta. En el callback:

- Si el `uri` no es nulo, llama a `viewModel.exportarCsv(uri)`.
- Si es nulo (el usuario cancela), llama a `viewModel.mostrarMensaje("Exportación cancelada")`.

Recibe `primario` para usar `Button` o `OutlinedButton`, `texto` para personalizar la etiqueta y `hayRegistros` para deshabilitarlo cuando no hay registros que exportar. Se deshabilita cuando `uiState.cargando` es true y, si el propio lanzamiento del selector falla, muestra "No se pudo abrir el selector de archivos". Se usa en Ajustes (seccion Datos) y en Resumen (accion principal).

#### `SelectorIntensidad`

Combina un texto "Intensidad: N", un `Slider` y etiquetas de extremos. El `valueRange` viene del rango del ambito. `steps` se calcula como `rango.last - rango.first - 1`, con minimo 0. Redondea el valor del slider a entero. Si recibe un error, lo muestra debajo.

#### `SelectorFotoPerfil`

Usa un unico launcher con un contrato de Activity Result **propio**, `TomarFotoConUri`, definido en el mismo archivo como `ActivityResultContract<Uri, Boolean>`:

- `createIntent(context, uri)` arma un `Intent(MediaStore.ACTION_IMAGE_CAPTURE)` con `MediaStore.EXTRA_OUTPUT` apuntando al archivo temporal, agrega `ClipData.newRawUri("foto_perfil", uri)` y los flags `FLAG_GRANT_READ_URI_PERMISSION | FLAG_GRANT_WRITE_URI_PERMISSION`.
- `parseResult(resultCode, intent)` devuelve `resultCode == Activity.RESULT_OK`.

Es funcionalmente equivalente al contrato estandar `ActivityResultContracts.TakePicture` (androidx.activity 1.8.0), pero mas defensivo: enviar el `Uri` tambien en el `ClipData` y marcar explicitamente los flags de lectura y escritura hace que el grant temporal hacia la app de camara sea confiable incluso con apps de camara OEM o de terceros, que no siempre honran el `EXTRA_OUTPUT` por si solo.

No solicita `CAMERA` (quien usa la camara es la aplicacion externa, con sus propios permisos; esta app solo recibe el resultado). El manifiesto declara `uses-feature android.hardware.camera` con `required="false"`, de modo que la app se puede instalar en equipos sin camara.

Los tres estados de captura (`capturaUri` y `capturaArchivo` como texto, y `capturando`) viven en `rememberSaveable`: sobreviven a la rotacion de pantalla y al process death, y el resultado pendiente se re-entrega al recrear la Activity, siguiendo el patron oficial de la Activity Result API.

Secuencia exacta al pulsar el boton (deshabilitado mientras `capturando` es true):

1. Se crea el archivo temporal con `FotoStorage.crearArchivoTemporal` y su `Uri` con `FotoStorage.uriParaArchivo` (`FileProvider`); ambos valores se guardan en los `rememberSaveable` antes de lanzar.
2. Se marca `capturando = true` y se lanza la camara del sistema.
3. Si el lanzamiento falla (por ejemplo, no hay app de camara), se limpia el estado, se borra el temporal y se llama a `onCamaraNoDisponible`.
4. En el callback: si el resultado no es `RESULT_OK` (el usuario cancelo), se borra el temporal y se llama a `onCamaraNoDisponible`.
5. Si fue exitoso, se decodifica con `FotoStorage.cargarDesdeUri` dentro de `withContext(Dispatchers.IO)`; el temporal se borra **siempre** en el `finally`, incluso si la decodificacion falla.
6. Si hay bitmap, se entrega a `onFotoCapturada`; si no, a `onCamaraNoDisponible`.

La imagen se muestra en un circulo de 104 dp. No usa galeria ni permisos de almacenamiento.

#### `ColoresAmbito`

Dos funciones exhaustivas sobre `Ambito`:

| Ambito | Color | Icono |
|---|---|---|
| Neurodesarrollo | `VerdeLemac` | `Psychology` |
| DBT | `AzulLemac` | `SelfImprovement` |
| Animo | `NaranjaLemac` | `Mood` |
| Adicciones | `MoradoLemac` | `Warning` |

Si se agrega un ambito nuevo, el `when` deja de compilar hasta que se complete. Es una proteccion util.

### 4.7 Utilidades

#### `FotoStorage`

Es el objeto que gestiona los archivos de la foto de perfil. Sus constantes definen el contrato: `perfil.png` en `filesDir`, temporales en `cacheDir/fotos/captura_*.jpg`, lado maximo de 1024 px y limpieza de temporales con mas de 24 horas.

- `crearArchivoTemporal(context)`: crea la carpeta `cacheDir/fotos` si hace falta, elimina los temporales con mas de 24 horas (`limpiarTemporalesAntiguos`) y devuelve un `File.createTempFile` dentro de ella. La cache esta excluida del respaldo automatico, asi que un temporal olvidado nunca sale del dispositivo.
- `uriParaArchivo(context, archivo)`: devuelve el `Uri` de `FileProvider.getUriForFile` con la authority `${context.packageName}.fileprovider`, es decir `com.example.limpio_moviles.fileprovider`. El provider esta registrado en `AndroidManifest.xml` (`exported="false"`, `grantUriPermissions="true"`) y apunta a `@xml/file_paths`, cuyo `<cache-path path="fotos/" />` cubre exactamente la ruta real del temporal; el mismo XML incluye el `files-path` de documentos de gestion.
- `cargarDesdeUri(context, uri)`: decodifica en dos pasos — primero `inJustDecodeBounds = true` para medir la imagen sin cargarla en memoria y calcular `inSampleSize` (`calcularMuestra`: potencia de 2 mientras el lado supere 1024 px), y recien entonces decodifica el bitmap reducido. Despues lee la orientacion EXIF (`leerOrientacion`) y la aplica (`aplicarOrientacion`) con las 8 variantes (`ROTATE_90/180/270`, `FLIP_HORIZONTAL/VERTICAL`, `TRANSPOSE`, `TRANSVERSE`), de modo que la rotacion de camara queda resuelta **antes** de mostrar o guardar. Si algo falla, devuelve `null`.
- `cargar(path)`: misma decodificacion en dos pasos para el archivo ya guardado, pero sin EXIF: el `perfil.png` se guardo ya orientado, asi que no hace falta corregirlo de nuevo.
- `guardar(context, bitmap)`: persiste el bitmap YA orientado como PNG al 100% en `filesDir/perfil.png` con escritura atomica: primero escribe en `perfil.png.tmp` y luego hace `renameTo` (con `copyTo` de respaldo si el rename falla); si la compresion no prospera, lanza error. Devuelve la ruta absoluta.

Todo el I/O pesado (decodificar y guardar) se invoca desde `Dispatchers.IO`: en el composable para `cargarDesdeUri` y en `RegistroViewModel.actualizarFoto` para `guardar`. No usa almacenamiento externo.

#### `NotificacionHelper`

- `CANAL_ID = "recordatorios_lemac"`.
- `ID_NOTIFICACION = 1001`.
- `crearCanal(context)`: crea un `NotificationChannel` con importancia `IMPORTANCE_DEFAULT` y textos de `strings.xml`. Solo actua en Android 8 o superior; como `minSdk` es 33, siempre se cumple.
- `mostrar(context)`: verifica permiso en Android 13 o superior, construye una notificacion con icono, titulo y texto generico, y la publica con `NotificationManagerCompat`.
- `puedeNotificar(context)`: comprueba `POST_NOTIFICATIONS`.

El texto de la notificacion no incluye datos del registro. Eso es coherente con el aviso de privacidad.

#### `RecordatorioScheduler`

- Trabajo unico: `"recordatorio_diario_lemac"`.
- Hora fija: 20:00 (`HORA_RECORDATORIO = 20`).
- Calcula el proximo horario: si las 20:00 de hoy ya pasaron, usa las 20:00 de manana.
- Crea un `PeriodicWorkRequest` de 1 dia con `setInitialDelay`.
- Lo encola con `enqueueUniquePeriodicWork` y politica `UPDATE`.
- `cancelar` llama a `cancelUniqueWork`.

WorkManager no garantiza precision exacta al milisegundo: puede retrasar la ejecucion por optimizaciones del sistema, bateria o Doze. Para la defensa conviene decir "recordatorio diario aproximado a las 20:00", no "alarma exacta".

#### `RecordatorioWorker`

Extiende `Worker`. En `doWork()` llama a `NotificacionHelper.mostrar(applicationContext)` y devuelve `Result.success()`. No hace trabajo pesado ni accede a la base de datos.

#### `Formato`

`formatearFecha(fechaHora)` usa `SimpleDateFormat("dd/MM/yyyy HH:mm", Locale.getDefault())`. Se usa en Home, Historial y Resumen. Al usar el locale del dispositivo, el formato puede variar en la practica; el patron base es dia/mes/anio y hora de 24 horas.

### 4.8 Tema

- `Color.kt` define la paleta: `VerdeLemac`, `VerdeClaro`, `ArenaLemac`, `SuperficieOscura`, `TextoOscuro`, `GrisTexto`, `NaranjaLemac`, `AzulLemac`, `MoradoLemac`.
- `Theme.kt` define `EsquemaClaro` y `EsquemaOscuro` con `lightColorScheme` y `darkColorScheme`. No usa color dinamico (`dynamicColor`), por lo que la identidad visual es fija.
- `LemacTheme` elige el esquema segun `isSystemInDarkTheme()` y aplica `Typography`.
- `Type.kt` usa `Typography()` por defecto.
- Los colores por ambito son independientes del tema y se aplican con `colorAmbito`.

## 5. Diagramas

### 5.1 Grafo de navegacion

```mermaid
flowchart TD
    Portal["Portal: Centro de aplicaciones (UnifiedApp)"]
    Portal -- "Tarjeta Bienestar" --> Inicio(["Inicio de LemacApp"])
    Portal -- "Tarjeta Gestión Documental" --> Gestion["Grafo de gestion documental (otro modulo)"]

    Inicio --> Decision{"Alias vacio?"}
    Decision -- "Si" --> Onboarding["onboarding"]
    Decision -- "No" --> Home["home"]

    Onboarding -- "Comenzar" --> Home

    Home -- "Tarjeta de ambito" --> RegistroNuevo["registro/{ambito}?id=-1"]
    Home -- "Historial" --> Historial["historial"]
    Home -- "Resumen" --> Resumen["resumen"]
    Home -- "Ajustes" --> Ajustes["ajustes"]

    Historial -- "Editar" --> RegistroEditar["registro/{ambito}?id=N"]
    Historial -- "Volver" --> Home
    Resumen -- "Volver" --> Home
    Ajustes -- "Volver" --> Home

    RegistroNuevo -- "Guardar o volver" --> Home
    RegistroEditar -- "Guardar o volver" --> Historial
```

Observacion: el formulario vuelve con `popBackStack()`. Por eso, si se abrio desde Home, vuelve a Home; si se abrio desde Historial, vuelve a Historial.

### 5.2 Diagrama de secuencia: guardar un registro

```mermaid
sequenceDiagram
    actor U as Usuario
    participant S as RegistroScreen
    participant VM as RegistroViewModel
    participant V as RegistroValidator
    participant R as RegistroRepository
    participant D as RegistroDao
    participant DB as Room

    U->>S: Completa el formulario y pulsa Guardar
    S->>VM: guardar()
    VM->>V: validar(uiState)
    V-->>VM: Map de errores

    alt Hay errores
        VM-->>S: uiState.errores actualizado
        S-->>U: Muestra errores bajo cada campo
    else Sin errores
        alt Se edita y el registro ya no existe
            VM->>R: obtener(editandoId)
            R-->>VM: null
            VM-->>S: mensaje "No se encontró el registro que intentas editar"
            S-->>U: Muestra el mensaje; no se crea nada
        else Crear o edicion valida
            VM->>R: obtener(editandoId) solo si edita
            R-->>VM: existente
            VM->>VM: Construye RegistroEntity<br/>(fechaHora original al editar; sincronizado = false)
            VM->>R: guardar(registro)
            alt id == 0
                R->>D: insertar(registro)
            else id != 0
                R->>D: actualizar(registro)
            end
            D->>DB: Operacion SQL
            DB-->>D: Resultado
            R-->>VM: Exito
            VM-->>S: guardadoExitoso = true y mensaje
            S-->>U: Confirmacion, espera 900 ms y vuelve atras
            DB-->>D: Notifica el cambio de tabla
            D-->>R: Flow emite la lista actualizada
            R-->>VM: Flow emite la lista actualizada
            VM-->>S: registros y resumen recalculados
        end
    end
```

La ultima parte es la clave reactiva: Room notifica el cambio a traves del `Flow`; `registros` y `resumen` se actualizan sin que la pantalla vuelva a consultar manualmente.

### 5.3 Diagrama de secuencia: recordatorio diario

```mermaid
sequenceDiagram
    actor U as Usuario
    participant A as AjustesScreen
    participant VM as RegistroViewModel
    participant P as PerfilRepository
    participant SC as RecordatorioScheduler
    participant WM as WorkManager
    participant W as RecordatorioWorker
    participant N as NotificacionHelper

    U->>A: Activa el interruptor
    A->>A: Verifica POST_NOTIFICATIONS
    alt Permiso concedido
        A->>VM: activarRecordatorio(true)
    else Permiso no concedido
        A->>U: Solicita POST_NOTIFICATIONS
        U-->>A: Acepta o rechaza
        alt Acepta
            A->>VM: activarRecordatorio(true)
        else Rechaza
            A-->>U: Mensaje "Permiso de notificaciones rechazado"
        end
    end

    VM->>P: guardarRecordatorio(true)
    VM->>SC: programar(context)
    SC->>WM: enqueueUniquePeriodicWork(1 dia, retraso hasta 20:00)
    Note over WM: El trabajo queda esperando
    WM->>W: doWork()
    W->>N: mostrar(context)
    N-->>U: Notificacion generica
```

Si el interruptor se apaga, el flujo es mas corto: `activarRecordatorio(false)` guarda `false` y `RecordatorioScheduler.cancelar` ejecuta `cancelUniqueWork`.

### 5.4 Modelo Room

```mermaid
erDiagram
    REGISTROS {
        int id PK
        string usuarioAlias
        string ambito
        string tipo
        int intensidad
        string contexto
        string estrategia
        string nota
        string estadoObjetivo
        long fechaHora
        boolean sincronizado
    }
```

Hay una sola tabla y no hay relaciones foraneas. `id = 0` se usa en memoria para indicar un registro nuevo; Room genera el id real al insertar.

## 6. Flujos detallados paso a paso

### 6.1 Onboarding

1. `MainActivity` monta `UnifiedApp()` dentro de `LemacTheme`; desde el portal se entra al grafo de bienestar, donde `LemacApp()` toma el control.
2. `LemacApp` crea el ViewModel. En su `init`, el ViewModel lee el alias de `PerfilRepository`.
3. Si el alias esta vacio, el destino inicial es `onboarding`.
4. `OnboardingScreen` mantiene alias, checkbox y error con `rememberSaveable`.
5. La persona puede tomar una foto opcional con `SelectorFotoPerfil`; si la toma, el ViewModel la guarda en disco y en preferencias.
6. El boton "Comenzar" esta deshabilitado hasta que el alias tenga al menos 3 caracteres y el checkbox de privacidad este marcado.
7. Al pulsar, `guardarAlias` recorta el alias, actualiza `perfil` y guarda en `SharedPreferences`.
8. `onFinalizar` navega a `home` con `popUpTo(onboarding) { inclusive = true }`.
9. A partir de ese momento, en futuros arranques el destino inicial sera `home` porque el alias ya no esta vacio.

### 6.2 Guardar un registro nuevo

1. En Home, el usuario toca una `TarjetaAmbito`.
2. Se navega a `Rutas.registro(ambito)`, que genera `registro/AMBITO?id=-1`.
3. `AppNavigation` parsea el ambito con `Ambito.desdeNombre` y convierte `id = -1` en `null`.
4. `RegistroScreen` ejecuta `prepararFormulario(ambito, null)` y el ViewModel crea `RegistroUiState(ambito = ambito)`.
5. El usuario elige un tipo en los chips y ajusta la intensidad.
6. Completa contexto, estrategia, estado objetivo (solo adicciones) y nota.
7. Cada cambio llama a un metodo `actualizar...` que hace `copy` del estado y elimina el error de ese campo.
8. Al pulsar "Guardar registro", `guardar()` llama a `RegistroValidator.validar`.
9. Si hay errores, se copian al estado y la pantalla los muestra. No se toca la base de datos.
10. Si no hay errores, se construye `RegistroEntity` con `id = 0`, alias actual (o `"Usuario de prueba"` si esta vacio), cadenas recortadas, `fechaHora = ahora` y `sincronizado = false`.
11. `RegistroRepository.guardar` ve `id == 0` y ejecuta `dao.insertar`.
12. Room inserta y notifica a los `Flow`; `registros` y `resumen` se actualizan.
13. El ViewModel marca `guardadoExitoso = true`, `cargando = false` y un mensaje.
14. La pantalla muestra la tarjeta de confirmacion, espera 900 ms, limpia el formulario y hace `popBackStack`.
15. Home vuelve a mostrarse con el nuevo registro como "ultimo" en su ambito.

### 6.3 Editar un registro

1. En Historial, "Editar" llama a `onEditar(registro)`.
2. `AppNavigation` navega a `Rutas.registro(ambito, registro.id)`.
3. `RegistroScreen` ejecuta `prepararFormulario(ambito, id)`.
4. El ViewModel pone `cargando = true` y lanza una corrutina en `viewModelScope`.
5. `RegistroRepository.obtener(id)` consulta `dao.obtenerPorId(id)`.
6. Si encuentra el registro, copia todos sus campos a `RegistroUiState` y guarda `editandoId = id`.
7. Si no lo encuentra (por ejemplo, fue eliminado en otra pantalla), deja un formulario vacio con el ambito recibido.
8. El usuario modifica y pulsa guardar. `guardar()` relee el registro con `obtener(editandoId)` antes de construir la entidad.
9. Si al releerlo ya no existe, no se crea nada nuevo: se muestra "No se encontró el registro que intentas editar" y el flujo termina ahi.
10. Si existe, `registroRepository.guardar` ve `id != 0` y ejecuta `dao.actualizar`.
11. La entidad se guarda **conservando la `fechaHora` original** del registro y con `sincronizado = false`: la edicion no reordena el historial (el DAO ordena por `fechaHora DESC`) ni cambia la ultima fecha del resumen, y el registro editado vuelve a la cola de pendientes para reenviarse en la sincronizacion simulada.
12. Se muestra "Registro actualizado" y se vuelve a Historial.

### 6.4 Eliminar un registro

1. En Historial, "Eliminar" no borra de inmediato: guarda el registro en `registroAEliminar`.
2. Se muestra un `AlertDialog` con el ambito y la advertencia de que no se puede deshacer.
3. "Cancelar" limpia `registroAEliminar`.
4. "Eliminar" llama a `viewModel.eliminar(registro)` y cierra el dialogo.
5. El ViewModel lanza la corrutina, llama a `registroRepository.eliminar` y este a `dao.eliminar`.
6. Room notifica el cambio; la lista se actualiza y la tarjeta desaparece.
7. El ViewModel publica "Registro eliminado" y la pantalla lo muestra con `Toast`.

### 6.5 Ver historial y filtrar

1. `HistorialScreen` obtiene `registros` con `collectAsStateWithLifecycle`.
2. El filtro local empieza en `null` ("Todos").
3. Los chips muestran "Todos" y un chip por cada `Ambito.entries`.
4. `filtrados` se recalcula cuando cambian los registros o el filtro.
5. Si la lista filtrada esta vacia, se muestra un estado vacio distinto segun si la base entera esta vacia o solo ese ambito.
6. Si hay datos, se dibuja un `LazyColumn` con `TarjetaRegistro`.
7. Cada tarjeta muestra color, icono, fecha, intensidad, tipo y solo los campos no vacios.
8. Las acciones Editar y Eliminar estan al pie de cada tarjeta.

### 6.6 Ver resumen

1. `ResumenScreen` obtiene `resumen` y `registros`.
2. `resumen` viene de `RegistroRepository.registros.map { ResumenCalculator.calcular(it) }`.
3. `ResumenCalculator` recorre los cuatro ambitos y calcula cantidad, promedio y ultima fecha.
4. La pantalla muestra el total de registros.
5. Calcula `maximo` como la mayor cantidad entre los ambitos.
6. Por cada ambito dibuja una tarjeta con promedio, ultima fecha y `BarraResumen`.
7. La barra compara la cantidad del ambito contra el maximo, no contra la intensidad.
8. Si no hay registros, todas las barras quedan en cero y las fechas muestran "sin registros".

### 6.7 Sincronizar con la API simulada

1. El usuario pulsa "Sincronizar" en Ajustes (seccion Datos); en Resumen la accion principal es la exportacion CSV.
2. `viewModel.sincronizar()` pone `cargando = true`.
3. `RegistroRepository.sincronizar()` pide los registros con `sincronizado = 0`.
4. Si no hay pendientes, devuelve `0` sin llamar a la API.
5. Si hay pendientes, llama a `FakeLemacApi.sincronizar`, que espera 700 ms y devuelve exito.
6. El repositorio marca esos ids con `dao.marcarSincronizados`.
7. Devuelve la cantidad y el ViewModel muestra "Sincronizados N registros" o "No hay registros pendientes".
8. Si la llamada falla, se muestra "No se pudo sincronizar" y no se marca nada.

Aclaracion importante: la sincronizacion es **simulada**. Los datos no salen del dispositivo. El campo `sincronizado` es una bandera local.

### 6.8 Activar el recordatorio

1. En Ajustes, el interruptor refleja `viewModel.perfil.recordatorioActivo`.
2. Al activarlo, la pantalla verifica `POST_NOTIFICATIONS`.
3. Si ya esta concedido, llama a `viewModel.activarRecordatorio(true)`.
4. Si no, lanza el permiso. Si se concede, activa; si se rechaza, muestra un mensaje y el interruptor queda apagado.
5. `activarRecordatorio(true)` actualiza el estado, guarda la preferencia y llama a `RecordatorioScheduler.programar`.
6. El scheduler calcula el proximo 20:00, crea un trabajo periodico de un dia y lo encola como trabajo unico.
7. Cuando WorkManager ejecuta el worker, `RecordatorioWorker.doWork()` llama a `NotificacionHelper.mostrar`.
8. `NotificacionHelper` verifica el permiso, construye la notificacion y la publica en el canal `recordatorios_lemac`.
9. Al apagar el interruptor se guarda `false` y se cancela el trabajo unico.

### 6.9 Foto de perfil

1. `SelectorFotoPerfil` crea un launcher con el contrato propio `TomarFotoConUri` (`ActivityResultContract<Uri, Boolean>`): lanza `Intent(MediaStore.ACTION_IMAGE_CAPTURE)` con `EXTRA_OUTPUT` hacia el archivo temporal, mas `ClipData.newRawUri("foto_perfil", uri)` y `FLAG_GRANT_READ_URI_PERMISSION | FLAG_GRANT_WRITE_URI_PERMISSION`. Es equivalente al estandar `ActivityResultContracts.TakePicture` (androidx.activity 1.8.0), pero mas defensivo ante apps de camara OEM de terceros: el `ClipData` junto con los flags garantiza que la app con permiso persista el grant temporal sobre el archivo.
2. Los estados `capturaUri`, `capturaArchivo` y `capturando` viven en `rememberSaveable`: sobreviven a la rotacion de pantalla y al process death, y el resultado pendiente se re-entrega al recrear la Activity (patron oficial de la Activity Result API).
3. Al pulsar el boton se abre la camara del sistema. Mientras la captura esta en curso, el boton queda deshabilitado para evitar capturas simultaneas. La app no pide permiso `CAMERA` porque quien toma la foto es la aplicacion externa.
4. El temporal se crea con `FotoStorage.crearArchivoTemporal` en `cacheDir/fotos/captura_*.jpg` (limpiando los de mas de 24 horas) y se comparte con la camara mediante un `Uri` de `FileProvider` (`com.example.limpio_moviles.fileprovider`), registrado en el manifiesto y acotado por `@xml/file_paths` a esa misma carpeta.
5. Si no hay app de camara, el lanzamiento falla o la captura se cancela (resultado distinto de `RESULT_OK`), se borra el temporal y se llama a `onCamaraNoDisponible`; en Onboarding y Ajustes ese callback muestra "No se capturo la foto".
6. Si la captura termina bien, el componente decodifica con `FotoStorage.cargarDesdeUri` fuera del hilo principal (`withContext(Dispatchers.IO)`): mide con `inJustDecodeBounds`, aplica `inSampleSize` hasta un lado maximo de 1024 px y corrige la orientacion EXIF (las 8 variantes) **antes** de entregar el bitmap. El temporal se borra siempre en el `finally`, incluso si la decodificacion falla.
7. El bitmap ya orientado se entrega a `onFotoCapturada`, que en ambas pantallas es `viewModel.actualizarFoto(it)`.
8. El ViewModel actualiza `fotoPerfil` en el hilo principal para que Compose la muestre.
9. Lanza una corrutina y guarda el PNG en `filesDir/perfil.png` a traves de `FotoPerfilStorage.guardar` (la implementacion Android delega en `FotoStorage.guardar`) dentro de `withContext(Dispatchers.IO)`; el guardado es atomico (escribe en `perfil.png.tmp` y renombra); si el guardado falla, muestra "No se pudo guardar la foto".
10. De vuelta en el hilo principal, actualiza `perfil.fotoPath` y guarda la ruta en `SharedPreferences`.
11. En el siguiente arranque, el `init` del ViewModel lee la ruta y carga el `Bitmap` con `FotoPerfilStorage.cargar` dentro de `withContext(Dispatchers.IO)`; luego asigna `fotoPerfil` en el hilo principal.

No hay permiso de camara: la foto la toma la app de camara del sistema, no esta app, y `uses-feature android.hardware.camera` se declara como opcional. Tampoco hay permiso de almacenamiento: el temporal vive en la cache interna y la imagen final en `filesDir`. La rotacion de camara queda resuelta de punta a punta: el EXIF se corrige antes de mostrar y de guardar, por eso la foto ya no sale rotada. Todo el trabajo con archivos (decodificar y guardar) se hace en `Dispatchers.IO` para no bloquear el hilo principal.

### 6.10 Cargar y borrar datos demo

Cargar:

1. El boton aparece en Home cuando no hay registros, y tambien en Ajustes.
2. `viewModel.cargarDemo()` lanza la corrutina y usa el alias actual o `"Usuario de prueba"`.
3. `RegistroRepository.cargarDemo(alias)` delega en `dao.insertarDemoSiVacio`, anotado con `@Transaction`: verificar si hay datos e insertar ocurren de forma atomica, sin ventana para una carrera.
4. Si ya hay al menos un registro, el DAO no inserta nada y devuelve `false`.
5. Si la base esta vacia, inserta cuatro registros, uno por ambito, con fechas de hace 1, 2, 3 y 4 dias y `sincronizado = false`, y devuelve `true`.
6. El ViewModel distingue ambos casos en el mensaje: "Datos de demostración cargados" cuando inserto, o "Ya hay registros; no se duplicaron los datos de ejemplo" cuando ya habia datos. Si la operacion falla, "No se pudieron cargar los datos de demostración".

Borrar:

1. En Ajustes, "Borrar todos los registros" abre un dialogo.
2. Al confirmar, `viewModel.borrarTodos()` llama a `registroRepository.eliminarTodos()`.
3. El DAO ejecuta `DELETE FROM registros`.
4. Se muestra "Registros eliminados".
5. No se borran el alias, la foto ni el estado del recordatorio; solo los registros.

### 6.11 Exportar los registros a CSV

1. El usuario pulsa **Exportar datos (CSV)** en Ajustes (seccion Datos) o en Resumen (accion principal).
2. `BotonExportarCsv` llama a `launcher.launch(viewModel.nombreArchivoCsv())`. El nombre sugerido es `lemac_datalab_yyyyMMdd_HHmmss.csv`.
3. El contrato `ActivityResultContracts.CreateDocument("text/csv")` abre el selector de documentos del sistema (SAF). El usuario elige carpeta y confirma el nombre; la app **no** pide permiso de almacenamiento.
4. El selector devuelve un `Uri` de destino. Si el usuario cancela, el `Uri` es `null` y se muestra "Exportación cancelada".
5. `BotonExportarCsv` llama a `viewModel.exportarCsv(uri)`.
6. `exportarCsv` pone `cargando = true` y lanza una corrutina en `viewModelScope`.
7. `RegistroRepository.obtenerTodos()` llama a `RegistroDao.obtenerTodos()`, que ejecuta `SELECT * FROM registros ORDER BY fechaHora DESC`.
8. Si la lista esta vacia, publica "No hay registros para exportar" y termina. En la practica el boton ya llega deshabilitado cuando no hay registros (`hayRegistros`), asi que este mensaje es una defensa del ViewModel para el caso de que la base quede vacia entre el render y la exportacion.
9. `RegistroCsvExporter.generar(lista)` construye el texto CSV.
10. La escritura la hace `ExportadorArchivo.escribir(uri, contenido)`; su implementación Android usa `contentResolver.openOutputStream(uri)` dentro de `Dispatchers.IO`. `RegistroCsvExporter.generar(lista)` se ejecuta dentro del mismo `runCatching` que la escritura, sin un `withContext` adicional alrededor de la generación.
11. Si la escritura devuelve un stream valido, publica "Datos exportados (N registros)"; si falla o el stream es nulo, "No se pudo exportar".
12. En `finally` se restaura `cargando = false`, y el boton vuelve a estar habilitado.

Detalles del formato que conviene poder explicar:

- **BOM UTF-8 (`\uFEFF`)**: se escribe al inicio para que Excel reconozca la codificacion y muestre bien los acentos.
- **CRLF (`\r\n`)**: se usa como salto de linea, compatible con Excel y con el estandar CSV.
- **Cabecera exacta**: `id,alias,ambito,tipo,intensidad,contexto,estrategia,nota,objetivo,fecha_hora_iso,fecha_hora_millis,sincronizado`.
- **Escapado RFC 4180**: si un campo contiene coma, comillas dobles, `\n` o `\r`, se encierra entre comillas dobles y cada comilla interna se duplica (`"` -> `""`).
- **Neutralizacion de formulas**: si un campo comienza con `=`, `+`, `-`, `@`, tabulador o retorno de carro, se le antepone un apostrofo (`'`) para que Excel o Google Sheets no lo interpreten como formula.
- **Fechas**: `fecha_hora_iso` usa `Instant.ofEpochMilli(fechaHora).toString()`; `fecha_hora_millis` conserva el valor numerico original.
- **Una fila por registro**, en el mismo orden que devuelve el DAO (mas reciente primero).
- **Texto plano**: el CSV no esta cifrado e incluye alias y notas; conviene guardarlo en un lugar privado.

`RegistroCsvExporter` es un objeto puro: no conoce Android, ni `Uri`, ni el sistema de archivos. Eso permite probarlo con JUnit sin emulador. La escritura real queda en `ExportadorArchivo` (su implementacion Android usa `contentResolver.openOutputStream`), que el ViewModel recibe inyectado y los tests sustituyen por un doble.

Aclaracion: exportar **no** reemplaza a la sincronizacion. La sincronizacion sigue siendo simulada con `FakeLemacApi` en Ajustes y no usa red; la exportacion es un archivo local real que el usuario decide donde guardar.

## 7. Reglas de validacion por ambito

### Tipos disponibles

| Ambito | Tipos exactos del codigo |
|---|---|
| Neurodesarrollo | Rutina, Tarea, Sobrecarga, Autorregulación |
| DBT | Mindfulness, Tolerancia al malestar, Regulación emocional, Efectividad interpersonal |
| Animo | Feliz, Tranquilo, Neutro, Ansioso, Triste, Irritable |
| Adicciones | Craving, Impulso, Recaída, Objetivo cumplido |

### Campos y rangos

| Ambito | Rango de intensidad | Tipo | Contexto | Estrategia | Estado objetivo | Nota |
|---|---|---|---|---|---|---|
| Neurodesarrollo | 1 a 5 | Obligatorio | Opcional | Obligatoria | No se muestra | Maximo 200 |
| DBT | 1 a 5 | Obligatorio | Opcional | Obligatoria | No se muestra | Maximo 200 |
| Animo | 1 a 5 | Obligatorio | Opcional | Opcional | No se muestra | Maximo 200 |
| Adicciones | 0 a 10 | Obligatorio | Obligatorio | Opcional | Opcional | Maximo 200 |

### Mensajes exactos del validador

| Clave | Condicion | Mensaje |
|---|---|---|
| `tipo` | Texto en blanco | "Selecciona un tipo" |
| `intensidad` | Fuera del rango | "La intensidad debe estar entre X y Y" |
| `contexto` | Adicciones sin contexto | "Indica el desencadenante" |
| `estrategia` | DBT sin estrategia | "Indica la habilidad practicada" |
| `estrategia` | Neurodesarrollo sin estrategia | "Indica la estrategia utilizada" |
| `nota` | Mas de 200 caracteres | "La nota no puede superar 200 caracteres" |

La interfaz, ademas, impide escribir mas de 200 caracteres en la nota y valida el alias con minimo 3 caracteres (esta ultima regla vive en las pantallas, no en `RegistroValidator`).

## 8. Estados y ciclo de vida

### Dos mecanismos de estado

| Mecanismo | Donde se usa | Para que |
|---|---|---|
| `mutableStateOf` | `uiState`, `perfil`, `fotoPerfil` en el ViewModel | Estado de Compose que debe provocar recomposicion |
| `StateFlow` | `registros`, `resumen` | Flujo reactivo derivado de Room, con ciclo de vida y valor inicial |

No son alternativas excluyentes: se usan para problemas distintos.

### `mutableStateOf` en el ViewModel

```kotlin
var uiState by mutableStateOf(RegistroUiState())
    private set
```

- `by` usa el delegado de Compose.
- `private set` impide que la UI reemplace el estado directamente; solo el ViewModel lo modifica.
- Cada `copy` crea un objeto nuevo, lo que ayuda a que Compose detecte el cambio.
- La UI lee `viewModel.uiState` y se recompone cuando cambia.

### `StateFlow` y `stateIn`

```kotlin
val registros: StateFlow<List<RegistroEntity>> = registroRepository.registros
    .stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = emptyList()
    )
```

- `registroRepository.registros` es un `Flow` de Room.
- `stateIn` lo convierte en `StateFlow` con un valor inicial.
- `SharingStarted.WhileSubscribed(5_000)` mantiene la recoleccion activa mientras haya suscriptores y durante 5 segundos despues de que el ultimo se desconecte. Asi se evita reiniciar la consulta por cambios de configuracion.
- `viewModelScope` asegura que la recoleccion se cancele cuando el ViewModel se destruya.
- `resumen` hace un `map` sobre el mismo flujo y aplica `ResumenCalculator.calcular`.

### `collectAsStateWithLifecycle`

Home, Historial y Resumen usan:

```kotlin
val registros by viewModel.registros.collectAsStateWithLifecycle()
```

Esta funcion convierte el `StateFlow` en estado de Compose y **suspende la recoleccion cuando la pantalla no esta visible** (por ejemplo, en segundo plano). Es la forma recomendada frente a `collectAsState`, porque respeta el ciclo de vida.

### `viewModelScope`

Todas las operaciones que pueden tardar se lanzan con `viewModelScope.launch`:

- Guardar un registro.
- Eliminar.
- Sincronizar.
- Cargar datos demo.
- Borrar todos.
- Cargar un registro para editar.

Si el ViewModel se destruye, las corrutinas se cancelan. Las funciones `suspend` del DAO se ejecutan sin bloquear el hilo principal.

### Estado local de pantalla

| Pantalla | Estado | Herramienta | Motivo |
|---|---|---|---|
| Onboarding | `alias`, `aceptaPrivacidad`, `errorAlias` | `rememberSaveable` | Sobrevive a rotacion y no necesita el ViewModel |
| Historial | `filtro`, `registroAEliminar` | `remember` | Es estado visual temporal |
| Ajustes | `alias`, `mostrarDialogoBorrado` | `rememberSaveable` / `remember` | Borrador del campo y visibilidad del dialogo |
| Varias | `SnackbarHostState` | `remember` | Objeto de UI estable |

### `LaunchedEffect`

Se usa para reaccionar a cambios con efectos secundarios:

- Preparar el formulario cuando cambian ambito o id.
- Limpiar mensajes al entrar.
- Mostrar `Snackbar` y luego limpiar el mensaje.
- Esperar 900 ms y volver atras tras guardar.
- Mostrar `Toast` en Historial y Ajustes.

### Ciclo de vida del ViewModel compartido

El ViewModel se crea en `LemacApp()` con `viewModel(factory = factory)`. Como `LemacApp` esta dentro de `setContent` de `MainActivity`, el ViewModel queda asociado al propietario de la Activity. Consecuencias:

- Sobrevive a cambios de configuracion como la rotacion.
- No se recrea al navegar entre destinos.
- El formulario y el perfil son compartidos por todas las pantallas.
- Se limpia cuando la Activity termina de forma definitiva.

La contrapartida es que `uiState` es unico para toda la app. Por eso `RegistroScreen` llama a `prepararFormulario` en un `LaunchedEffect` al entrar, y por eso el mensaje se limpia despues de mostrarse.

## 9. Permisos

| Permiso | Declarado en manifiesto | Donde se solicita | Si se concede | Si se deniega |
|---|---|---|---|---|
| `POST_NOTIFICATIONS` | Si | `AjustesScreen` al activar el recordatorio | Se activa el recordatorio y se programa el trabajo | Se muestra "Permiso de notificaciones rechazado" y el interruptor queda apagado. |

Detalles:

- La app **no declara `CAMERA`**. La foto de perfil se captura delegando en la app de camara del sistema mediante un Intent `ACTION_IMAGE_CAPTURE` con `EXTRA_OUTPUT` hacia un archivo temporal propio, compartido con un `FileProvider` (`com.example.limpio_moviles.fileprovider`, `exported="false"`, `grantUriPermissions="true"`): la app externa accede al hardware con sus propios permisos y esta app solo recibe el resultado. Si la camara no esta disponible o la captura se cancela, se muestra "No se capturo la foto" y la app sigue funcionando.
- El manifiesto declara `android.hardware.camera` con `required="false"`, por lo que la app puede instalarse en dispositivos sin camara.
- No se pide permiso de almacenamiento: la foto se guarda en `filesDir`.
- No se declara `INTERNET` para el módulo de bienestar; su sincronizacion es local y simulada. Desde IT3 el manifiesto sí declara `INTERNET` para los documentos del módulo de gestión; hoy apunta al backend FastAPI real. El cleartext está limitado a `10.0.2.2`, `localhost` y `127.0.0.1`, más la IP LAN que se añada al XML; con HTTPS no hay que ampliar la lista.
- No se usan alarmas exactas ni `SCHEDULE_EXACT_ALARM`; el recordatorio usa WorkManager.
- Como `minSdk` es 33, todas las versiones soportadas son Android 13 o superior; los chequeos de version en `NotificacionHelper` son defensivos, pero no cambian el comportamiento en la practica.

## 10. Pruebas existentes

> Nota IT3: desde la actividad IT3 existe una integracion de red real contra `GET /documentos` con Retrofit, el manifiesto declara `INTERNET` y la suite subio a **95 pruebas en el arbol** (33 de bienestar + 62 de gestion documental: 14 de red y 5 de regresion de `BASE_URL` mas las 43 previas). El informe original cito 90 por omission de `ApiConfigTest`; aqui se corrige. El detalle completo esta en [INTEGRACION_API_IT3.md](INTEGRACION_API_IT3.md).

> Nota de hardening (19 de noviembre de 2026): la suite JVM quedo en **105 pruebas** (33 de bienestar + 72 de gestion documental; +5 de `ApiConfigTest` y +10 de `SesionRepositoryTest`) y se agregaron **9 pruebas instrumentadas** (8 de siembra Room + 1 smoke Compose), compiladas pero no ejecutadas porque `adb` no está en el PATH y no hay dispositivo/emulador conectado. Detalle en [NOTAS_TECNICAS.md](NOTAS_TECNICAS.md).

> Nota vigente (25 de noviembre de 2026): la suite JVM es de **104 pruebas** (33 + 71). `ApiConfigTest` pasó de 5 a 4 al salir la URL de `local.properties`; por eso el total bajó de 105 a 104 sin que se eliminaran pruebas funcionales.

La app unificada tiene **104 pruebas unitarias JVM** con JUnit 4: 33 del modulo de bienestar, en `app/src/test/java/com/example/limpio_moviles/` (9 del validador, 4 del resumen, 8 del generador CSV, 5 del repositorio con DAO falsificado y 7 del ViewModel en JVM), y 71 del modulo de gestion documental, en `app/src/test/java/com/example/gestiondocumental/` (4 de invariantes de la URL, 10 de sesion, 4 de validadores, 7 de permisos, 9 de carga de permisos, 6 del flujo de modificacion, 9 de reportes, 8 de tipos MIME, 6 del contrato JSON de IT3, 4 del repositorio remoto con `MockWebServer` y 4 del ViewModel remoto). Esta seccion detalla las del modulo de bienestar y las nuevas de hardening; el desglose completo de gestion esta en el README, en [INTEGRACION.md](INTEGRACION.md), en [INTEGRACION_API_IT3.md](INTEGRACION_API_IT3.md) y en [NOTAS_TECNICAS.md](NOTAS_TECNICAS.md).

### `RegistroValidatorTest` (9 pruebas)

1. Formulario valido de neurodesarrollo sin errores.
2. Tipo en blanco produce error en `tipo`.
3. Intensidad fuera de rango en animo produce error en `intensidad`.
4. Intensidad valida en adicciones (incluido 0) no produce error.
5. Adicciones exige contexto.
6. DBT exige estrategia.
7. Neurodesarrollo exige estrategia.
8. Nota de 201 caracteres produce error.
9. Nota de exactamente 200 caracteres no produce error.

### `ResumenCalculatorTest` (4 pruebas)

1. Lista vacia devuelve cuatro resumenes con cantidad 0, promedio 0.0 y ultima fecha nula.
2. Con registros repartidos calcula cantidad, promedio y ultima fecha por ambito.
3. Un ambito sin registros queda en cero aunque otros tengan datos.
4. `ultimaFecha` es el maximo de las fechas del ambito.

### `RegistroCsvExporterTest` (8 pruebas)

1. La salida empieza con el BOM UTF-8 y la cabecera exacta aparece justo despues.
2. Un registro completo genera la fila con todos los campos en el orden esperado.
3. Un campo con coma, comillas dobles y salto de linea se escapa con comillas y comillas internas dobladas (RFC 4180).
4. Una lista vacia produce solo BOM, cabecera y CRLF.
5. `nombreArchivo(millis)` cumple el patron `lemac_datalab_yyyyMMdd_HHmmss.csv`.
6. Un campo que empieza como formula de hoja de calculo (`=`, `+`, `-`, `@`) se neutraliza con un apostrofo.
7. Un retorno de carro aislado se escapa entre comillas.
8. Las filas usan CRLF y no quedan `\n` sueltos.

### `RegistroRepositoryTest` (5 pruebas, con un DAO falsificado)

1. Guardar un registro nuevo (id 0) inserta y devuelve true.
2. Guardar un registro existente actualiza y devuelve true, conservando la `fechaHora` original (el test fija `1_000L` y la verifica despues del update).
3. Guardar devuelve false si el registro a editar ya no existe (el update afecto cero filas y no se inserto nada).
4. `cargarDemo` inserta cuatro registros cuando la base esta vacia.
5. `cargarDemo` no duplica datos si ya hay registros.

### `RegistroViewModelTest` (7 pruebas, en JVM sin Robolectric)

Corre con `kotlinx-coroutines-test`: `Dispatchers.setMain` con un `StandardTestDispatcher` y `advanceUntilIdle`. Usa un DAO falso, un `PerfilRepository` falso y dobles de `FotoPerfilStorage`, `RecordatorioProgramador` y `ExportadorArchivo`; inyecta un reloj fijo.

1. Crear un registro usa el reloj inyectado y guarda con `sincronizado = false`, mensaje "Registro guardado" y una sola insercion.
2. Editar conserva la `fechaHora` original, actualiza (no inserta), fuerza `sincronizado = false` y muestra "Registro actualizado".
3. Editar un registro que ya no existe muestra "No se encontró el registro que intentas editar" sin insertar ni actualizar.
4. Un formulario con errores de validacion no llama al repositorio y expone los errores por campo.
5. `cargarDemo` con base vacia inserta los datos y muestra "Datos de demostración cargados".
6. `cargarDemo` con datos existentes no duplica y avisa que ya habia registros.
7. `cargarDemo` muestra "No se pudieron cargar los datos de demostración" cuando el repositorio falla.

### `ApiConfigTest` (4 pruebas, invariantes de la URL)

Blinda las invariantes de la URL que usa Retrofit. Antes eran 5: la prueba del valor exacto se retiró cuando la IP dejó de estar escrita en el código y pasó a `api.base.url` de `local.properties`.

1. `ApiConfig.BASE_URL` termina en `/` (obligatorio para Retrofit).
2. `ENDPOINT_DOCUMENTOS` es `documentos`.
3. La URL compuesta termina en `/documentos`.
4. La URL no contiene `127.0.0.1` ni `localhost` (loopback del teléfono, no del PC).

### `SesionRepositoryTest` (10 pruebas, JVM con DAOs falsos)

Usa `runTest` de `kotlinx-coroutines-test` y dobles de `UsuarioDao`/`AuditoriaDao` que pueden lanzar errores ordinarios o `CancellationException`:

1. Login correcto: normaliza el correo, setea `actual` y registra `LOGIN`/`OK`.
2. Correo inexistente: `failure` con "No existe una cuenta con ese correo." y registra `LOGIN_FALLIDO`.
3. Cuenta inactiva: `failure` con "La cuenta está desactivada. Contacta a RR.HH."
4. Clave incorrecta: `failure` con "Clave incorrecta." y registra `LOGIN_FALLIDO`.
5. Si la auditoria falla con un error ordinario, el login sigue siendo `success` y `actual` queda seteado (best-effort).
6. Si el DAO de usuarios falla, `failure` con "No se pudo acceder a los datos locales. Intenta nuevamente." y sin auditoria.
7. Si el DAO lanza `CancellationException`, se propaga sin devolver `failure` ni auditar (M1).
8. Si la auditoria del login lanza `CancellationException`, se propaga y **la sesion no queda iniciada** (m10).
9. `cerrarSesion()` con auditoria cancelada propaga y deja `actual` en `null` (finally).
10. `cerrarSesion()` exitosa registra `LOGOUT` y limpia `actual`.

### Pruebas instrumentadas (`app/src/androidTest`, 9 pruebas)

- `SembradorInstrumentedTest` (8): base Room **real en memoria**. Verifica conteos iniciales (7/6/4/7/1/1), idempotencia, reparacion de siembras parciales, usuarios preexistentes sin duplicar, uso de ids reales con `sqlite_sequence` adelantado, reversion total ante un trigger que aborta la insercion de versiones, e integridad referencial de las versiones.
- `PortalSmokeTest` (1): `createAndroidComposeRule<MainActivity>()` comprueba que el portal muestra las dos tarjetas sin esperar a la siembra asincrona.

Se compilan con `./gradlew :app:assembleDebugAndroidTest` (verificado `BUILD SUCCESSFUL`) pero **no se ejecutaron**: el entorno no tiene `adb` ni dispositivo. Con emulador disponible, `./gradlew :app:connectedDebugAndroidTest`.

### Que no esta probado

- Room y el DAO real **del modulo de bienestar** (su repositorio se prueba con un DAO falsificado). El modulo de gestion documental **si** tiene 8 pruebas instrumentadas de Room real sobre `Sembrador`.
- La escritura real del archivo y el selector SAF (la generacion del texto si esta probada; `ExportadorArchivo` se sustituye por un doble en los tests).
- La interfaz Compose mas alla del smoke del portal (1 prueba instrumentada); el resto de pantallas de bienestar y gestion no tienen tests de UI.
- WorkManager y las notificaciones.
- La captura de foto (el contrato custom, el FileProvider y la correccion EXIF no tienen pruebas).
- Los ViewModels de gestion documental (se prueban sus repositorios y modelos, no `SesionViewModel`/`DocumentosViewModel`).

El ViewModel de bienestar ya no es deuda: `RegistroViewModelTest` cubre creacion, edicion, edicion inexistente, validacion y carga demo (7 pruebas) en la JVM, sin `Robolectric`.

La carpeta `app/src/androidTest` **si existe** desde el cierre de hardening: contiene 8 pruebas de siembra Room y 1 smoke Compose del portal. Estan compiladas, pero aun no ejecutadas en este entorno porque `adb` no está en el PATH y no hay dispositivo/emulador conectado.

Comandos:

```bash
# JVM (104 pruebas)
./gradlew :app:testDebugUnitTest

# Instrumentadas: compilar siempre; ejecutar solo con emulador/dispositivo y adb
./gradlew :app:assembleDebugAndroidTest
./gradlew :app:connectedDebugAndroidTest
```

Verificacion previa (12 de noviembre de 2026, antes de IT3), con clean build: `clean compileDebugKotlin testDebugUnitTest assembleDebug` con `BUILD SUCCESSFUL`, `testDebugUnitTest` con 76/76 aprobadas (33 de bienestar + 43 de gestion documental), y APK de debug de ~62 MB (64,915,563 bytes) en `app/build/outputs/apk/debug/app-debug.apk`. Verificacion de IT3 (15 de noviembre de 2026): `./gradlew :app:compileDebugKotlin :app:testDebugUnitTest --console=plain --no-daemon` con `BUILD SUCCESSFUL`; el arbol de `d648c7e` tenia **95 pruebas** (33 de bienestar + 62 de gestion documental). El informe de IT3 documento 90/90 por omission de `ApiConfigTest` en el inventario; recuento corregido a 95. **Verificacion del hardening (19 de noviembre de 2026, commit `8832145`): 105/105 pruebas JVM aprobadas, 0 fallidas (33 de bienestar + 72 de gestion documental).** Verificacion vigente (25 de noviembre de 2026): **104/104 pruebas JVM aprobadas, 0 fallidas** (33 + 71). `./gradlew :app:assembleDebugAndroidTest` `BUILD SUCCESSFUL` con 9 pruebas instrumentadas compiladas, sin ejecutar por ausencia de `adb`/dispositivo. Entorno: JVM 21, Android SDK en `/home/simon/Android/Sdk` y `google-chrome` en `/usr/bin/google-chrome`. Se mantiene el manifest fusionado sin `uses-permission` de `CAMERA` y con el `FileProvider` y su `file_paths`; desde IT3 declara `INTERNET`, hoy para el backend FastAPI real.

## 11. Limitaciones reales del MVP

Conviene decirlas con claridad en la disertacion, porque demuestran criterio:

1. **No hay backend para bienestar.** `FakeLemacApi` solo espera y devuelve exito. No hay HTTP, autenticacion ni servidor en ese módulo; la funcionalidad Documentos sí consume el backend FastAPI de `backend/`.
2. **No hay cifrado.** Room y `SharedPreferences` guardan en claro dentro del sandbox de la app.
3. **El backup esta acotado, pero la base sigue sin cifrar.** `allowBackup="true"` se mantiene. Las reglas incluyen explicitamente Room (`database`) y las `SharedPreferences` (`sharedpref`: alias/seudonimo y ruta de foto), y excluyen explicitamente la foto (`file/perfil.png`). La cache no se incluye porque la plataforma la excluye siempre de forma automatica y, al usar `<include>`, la lista de respaldo es una allowlist limitada a Room y `SharedPreferences`; el XML no declara una exclusion de cache. Se aplican igual en `backup_rules.xml` (API 30 o inferior) y en `data_extraction_rules.xml` para `<cloud-backup>` y `<device-transfer>` (API 31 o superior). Falta cifrar la base de datos.
4. **No hay migraciones.** `fallbackToDestructiveMigration()` puede borrar datos al cambiar la version de la base.
5. **Hay pocas pruebas instrumentadas y casi ninguna de UI.** Desde el hardening existen 8 de siembra Room sobre base real y 1 smoke Compose del portal, pero estan compiladas y **no ejecutadas** en este entorno (`adb` no está en el PATH y no hay dispositivo/emulador conectado); las demas pantallas no tienen cobertura de interfaz.
6. **El ViewModel es unico y compartido.** Para una app mas grande convendria separar ViewModels por pantalla o por flujo.
7. **La sincronizacion no resuelve conflictos.** Solo marca pendientes como sincronizados.
8. **La edicion re-encola el registro para sincronizar.** Editar conserva la fecha original pero fuerza `sincronizado = false`, asi que el registro editado se reenvia completo en la siguiente sincronizacion simulada. Es intencional (el cambio debe llegar al "servidor"), pero una API real necesitaria manejo de conflictos o idempotencia.
9. **La carga demo es todo o nada.** `insertarDemoSiVacio` inserta los cuatro ambitos juntos cuando la base esta vacia; no hay seleccion parcial de ambitos ni datos demo configurables.
10. **El recordatorio es aproximado y fijo a las 20:00.** WorkManager no garantiza puntualidad exacta y no hay configuracion de hora.
11. **La exportacion CSV es texto plano y no esta cifrada.** Incluye alias y notas, y se guarda donde el usuario elija; conviene tratarla como informacion privada. Tampoco hay borrado selectivo por ambito: solo borrado total.
12. **No hay accesibilidad avanzada ni pruebas con TalkBack.** Hay algunas descripciones semanticas, pero no una auditoria.
13. **El nombre del paquete sigue siendo `com.example.limpio_moviles`.** Para publicar en una tienda habria que cambiarlo.
14. **La foto de perfil es opcional y depende de la camara del sistema.** Si el dispositivo no tiene camara o la captura se cancela, el perfil queda sin foto o conserva la anterior; no hay forma de elegir una imagen desde la galeria.
15. **No hay bloqueo de capturas de pantalla.** La notificacion es generica, pero la app no usa `FLAG_SECURE`.

## 12. Preguntas frecuentes de defensa

### Por que se uso Room y no solo SharedPreferences

Porque los registros son una coleccion estructurada, necesitan consultas ordenadas, filtros por ambito, actualizaciones y observacion reactiva. Room ofrece SQLite con verificacion en compilacion, DAO tipado y `Flow`. `SharedPreferences` se reserva para datos simples de perfil: alias, ruta de foto y un booleano.

### Por que se usa un ViewModel

Porque separa la logica de presentacion de la interfaz, sobrevive a cambios de configuracion y permite lanzar corrutinas con `viewModelScope`. Ademas, la UI queda enfocada en mostrar estado y enviar eventos.

### Por que hay repositorios si la app es pequena

Porque ocultan la fuente de datos y permiten cambiar la implementacion sin tocar el ViewModel. El caso mas claro es `LemacApi`: hoy es `FakeLemacApi`; manana podria ser una implementacion con Retrofit y el repositorio mantendria el mismo contrato. Tambien facilitan las pruebas.

### Por que la API es simulada

Porque el objetivo del MVP es demostrar el flujo de sincronizacion sin depender de un servidor, credenciales ni red. La simulacion es determinista, no expone datos y permite explicar la arquitectura. La interfaz `LemacApi` deja preparado el reemplazo.

### Como se protege la privacidad

- Se usa alias, no nombre real.
- Los datos quedan en el dispositivo.
- No habia permiso `INTERNET` (antes de IT3). Desde IT3 sí existe, para los documentos: primero contra el mock local y hoy contra el backend FastAPI real, con cleartext restringido al equipo local/IP LAN añadida explícitamente.
- La foto se guarda en almacenamiento interno.
- Las notificaciones no muestran datos del registro.
- La app advierte que es un MVP con datos ficticios y que no debe usarse con datos reales de salud.

Con honestidad, tambien hay que decir que no hay cifrado. El backup esta acotado a Room y preferencias, excluye explicitamente la foto y no incluye la cache (la plataforma la excluye automaticamente y la lista de `<include>` es una allowlist), pero la base de datos sigue sin cifrar; eso queda para produccion.

### Que pasa si no hay camara o se cancela la captura

La app sigue funcionando. `SelectorFotoPerfil` llama a `onCamaraNoDisponible`, la pantalla muestra "No se capturo la foto" y el perfil queda sin foto o conserva la anterior. No hay permiso de camara que denegar.

### Que pasa si se deniega el permiso de notificaciones

El interruptor no se activa, no se programa el trabajo y se muestra un mensaje. La app sigue funcionando sin recordatorios.

### Por que se usa WorkManager para el recordatorio

Porque es la API recomendada para trabajo diferible y garantizado por el sistema, sobrevive a reinicios del dispositivo y no requiere que la app este abierta. No es una alarma exacta; por eso se habla de recordatorio aproximado.

### Por que `SharingStarted.WhileSubscribed(5_000)`

Porque evita reiniciar la consulta de Room ante cambios breves de ciclo de vida, como una rotacion, y libera la recoleccion cuando la UI deja de observar. El valor de 5 segundos es un margen de gracia.

### Por que se usa `collectAsStateWithLifecycle`

Porque respeta el ciclo de vida: deja de recolectar cuando la pantalla no esta visible y evita trabajo innecesario. Es la practica recomendada por Android.

### Por que hay `mutableStateOf` y `StateFlow` a la vez

Porque resuelven problemas distintos. `mutableStateOf` es comodo para estado de formulario que la UI modifica mediante eventos. `StateFlow` es mejor para flujos derivados de una fuente reactiva como Room, con valor inicial y ciclo de vida controlado.

### Por que el ViewModel es compartido por todas las pantallas

Porque simplifica el MVP y permite que el formulario y el perfil esten disponibles al navegar. La contrapartida es que el estado es global a la app; en una version mas grande convendria separar por pantalla.

### Por que se usa KSP

Porque Room necesita generar codigo a partir de las anotaciones. KSP es el procesador de simbolos recomendado por Kotlin, mas rapido que KAPT y compatible con el compilador actual.

### Por que `fallbackToDestructiveMigration`

Porque en un MVP con version 1 se prioriza no bloquear el arranque ante un cambio de esquema. En produccion se reemplazaria por migraciones explicitas para no perder datos.

### Que falta para produccion

- Backend real con autenticacion y cifrado en transito.
- Cifrado local o almacenamiento seguro.
- Migraciones de Room.
- Pruebas instrumentadas, de integracion y end-to-end.
- Politica de backup y borrado de datos.
- Consentimiento informado y cumplimiento normativo.
- Exportacion de datos y borrado por ambito.
- Configuracion de la hora del recordatorio y alarmas mas precisas si se requieren.
- Accesibilidad auditada.
- Paquete con dominio propio y firma de release.
- Monitoreo de errores y analitica solo con consentimiento.

### Se puede usar con datos reales de salud

No. El propio codigo y los textos de la app lo advierten: es un MVP con datos ficticios o sinteticos, no es diagnostico ni tratamiento. Usar datos reales requeriria un analisis de privacidad, seguridad y normativa que el proyecto no incluye.

### Que pasa si no hay internet

La app funciona igual. No hay llamadas de red reales. La sincronizacion simulada solo espera 700 ms y marca los registros como sincronizados localmente.

### Donde se guarda la foto

En `context.filesDir/perfil.png`, dentro del almacenamiento interno de la aplicacion. Se escribe de forma atomica (temporal + rename) y ya orientada segun EXIF. La ruta se guarda en `SharedPreferences` con la clave `foto_path`; el archivo temporal de captura vive en la cache y se borra tras el uso.

### Que pasa al editar un registro

Se abre el mismo formulario con los datos cargados. Al guardar se actualiza la fila completa **conservando la `fechaHora` original** del registro y se marca `sincronizado = false`: el registro editado vuelve a la cola de pendientes y se reenvia en la sincronizacion simulada, pero no cambia de lugar en el historial (el DAO ordena por `fechaHora DESC`) ni altera la ultima fecha del resumen. Si el registro ya no existe al momento de guardar, se muestra "No se encontró el registro que intentas editar" y no se crea nada.

## 13. Resumen para memorizar

Si hubiera que resumir el proyecto en una frase por capa:

- **UI:** pantallas Compose que muestran estado y emiten eventos.
- **ViewModel:** unico dueno del estado de presentacion y de las corrutinas.
- **Repositorios:** fachadas que combinan Room, preferencias, la API simulada de bienestar y el cliente Retrofit del backend de documentos.
- **Datos:** Room para registros, `SharedPreferences` para perfil, archivo interno para la foto.
- **Navegacion:** una Activity, un `NavHost`, rutas con ambito e id.
- **Recordatorios:** WorkManager periodico, worker y notificacion generica.
- **Privacidad:** datos locales en bienestar; documentos consultan el backend real; advertencias y limitaciones documentadas.
- **Pruebas:** 104 pruebas unitarias JVM en la app unificada (33 de bienestar: validador, resumen, generador CSV, repositorio con DAO falsificado y ViewModel en JVM; 71 de gestion documental, incluidas las 14 de IT3, las 4 de invariantes de la URL y las 10 de `SesionRepositoryTest`) mas 9 instrumentadas (8 de siembra Room y 1 smoke Compose), compiladas pero no ejecutadas porque `adb` no está en el PATH y no hay dispositivo/emulador conectado.
