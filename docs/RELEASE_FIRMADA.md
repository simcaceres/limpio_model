# Release firmada y APK (guía DSY1105 Semana 15)

Esta guía registra el estado **real** de la variante release de `limpio_model` según la guía de estudio **DSY1105 Semana 15 — Compilación segura y APK firmado**. La diferencia entre debug y release importa: que la app funcione con ▶ Run no demuestra que el artefacto que se entrega funcione instalado.

## 1. Checklist de la guía Semana 15 con estado real

| Requisito / evidencia de la guía | Estado real | Evidencia |
|---|---|---|
| El proyecto sincroniza y **compila** | **SÍ** | `./gradlew :app:assembleDebug` → `BUILD SUCCESSFUL`. |
| Pruebas unitarias ejecutadas | **SÍ: 104/104 JVM**, 0 fallos | `./gradlew :app:testDebugUnitTest`; 33 de bienestar + 71 de gestión documental. |
| La variante **release compila** | **SÍ** | `./gradlew :app:assembleRelease` → `BUILD SUCCESSFUL` (tras corregir las reglas XML de backup que bloqueaban lint). |
| **APK firmado** generado | **SÍ** | `app/build/outputs/apk/release/app-release.apk` (47 557 507 bytes); `apksigner verify` → `Verifies`, esquema v2, un firmante. |
| Instalación en dispositivo/emulador y apertura desde el launcher | **PENDIENTE DE EVIDENCIA DEL ESTUDIANTE** | No hay dispositivo conectado en este entorno; el smoke instrumentado solo compila. |
| Navegación, formularios, persistencia, REST y escenario de error en la release | **PENDIENTE DE EVIDENCIA DEL ESTUDIANTE** | La guía exige probar el artefacto instalado; todavía no hay registro de esa prueba. |
| 9 pruebas instrumentadas (8 Room + 1 smoke Compose) | **Compilan SÍ / ejecutadas NO** | `assembleDebugAndroidTest` correcto; `connectedDebugAndroidTest` requiere `adb` y dispositivo. |
| Sin claves, tokens ni contraseñas reales en código o repositorio | **SÍ** | Keystore fuera del repo; credenciales en archivo local no versionado; `local.properties` y `*.jks` ignorados por Git. |
| GitHub contiene los últimos cambios | **Pendiente de commit/push** (lo gestiona github-agent) | No se publican secretos de firma. |

> Conclusión técnica: la parte de compilación y firma está lista; la **validación en dispositivo es la única evidencia que falta** para cerrar la actividad de la Semana 15.

## 2. Datos de firma (sin secretos en la documentación)

| Dato | Valor |
|---|---|
| Keystore | `/home/simon/Descargas/limpio_moviles-release.jks` (fuera del repositorio) |
| Alias | `appRelease` |
| Formato / algoritmo | JKS, RSA 2048 bits, certificado autofirmado |
| Validez | 10 000 días (25-11-2026 → 12-04-2054) |
| Certificado | `CN=Limpio Moviles Release, OU=DSY1105, O=limpio_moviles, L=Santiago, ST=RM, C=CL` |
| Contraseñas del keystore y de la clave | **No se escriben aquí.** Están en un archivo local separado (`/home/simon/Descargas/limpio_moviles-release-credenciales.txt`, permisos 600) y se leen desde `local.properties`, que está ignorado por Git. |

`app/build.gradle.kts` crea `signingConfigs.release` solo cuando `local.properties` define `keystore.file`, `keystore.password`, `keystore.alias` y `keystore.keyPassword`, y la asocia al build type `release`. Las contraseñas **nunca** aparecen en `build.gradle.kts` ni en este documento.

### Qué NO subir a GitHub

- `*.jks`, `*.keystore`, `keystore.properties`.
- `local.properties` (ruta del SDK, URL base y credenciales de firma locales).
- El archivo local con las contraseñas de firma.
- `.env` del backend (contiene `DATABASE_URL` y `SECRET_KEY`).

`backend/.gitignore` y el `.gitignore` raíz ya excluyen estos artefactos. Si una clave o contraseña llegó a subirse, borrarla del último commit no la elimina: Git conserva el historial. Hay que informar la situación y rotar/reemplazar las credenciales.

## 3. Generar la release

```bash
# Desde la raíz del repositorio
./gradlew :app:assembleRelease

# Windows
gradlew.bat :app:assembleRelease
```

Salida esperada:

```text
app/build/outputs/apk/release/app-release.apk
```

No confundir los archivos:

| Archivo | Significado |
|---|---|
| `app-debug.apk` | Debug; no es la evidencia de release. |
| `app-release-unsigned.apk` | Release sin firmar; todavía no cumple. |
| `app-release.apk` | Artefacto firmado que se instala y se prueba. |

`versionCode = 1` y `versionName = "1.0"` (`app/build.gradle.kts`). Para actualizar una instalación existente deben coincidir `applicationId` y certificado de firma, y subir `versionCode`; perder el keystore impide actualizar esa instalación.

## 4. Verificar la firma con `apksigner`

```bash
# Linux: usar la versión de build-tools instalada
/home/simon/Android/Sdk/build-tools/37.0.0/apksigner verify --verbose --print-certs \
  app/build/outputs/apk/release/app-release.apk
```

```bat
:: Windows (ajustar la versión de build-tools instalada)
%ANDROID_HOME%\build-tools\37.0.0\apksigner.bat verify --verbose --print-certs app\build\outputs\apk\release\app-release.apk
```

Resultado verificado en este equipo:

```text
Verifies
Verified using v1 scheme (JAR signing): false
Verified using v2 scheme (APK Signature Scheme v2): true
Number of signers: 1
V2 Signer: certificate DN: CN=Limpio Moviles Release, OU=DSY1105, O=limpio_moviles, L=Santiago, ST=RM, C=CL
V2 Signer: certificate SHA-256 digest: 93:24:E9:47:99:A9:78:95:8D:10:8B:8C:D6:19:EA:EC:B2:52:10:2E:C4:BF:0A:42:0C:93:69:48:D5:12:F2:61
```

El comando no pide ni imprime contraseñas: solo verifica el APK. Para inspeccionar el keystore se puede usar `keytool -list -v -keystore <ruta>` con la contraseña leída del archivo local, sin pegarla en comandos compartidos ni en la documentación.

## 5. Instalación y prueba de la release (pendiente)

Cuando haya dispositivo o emulador disponible:

```bash
adb devices
adb install app/build/outputs/apk/release/app-release.apk
# para reinstalar una versión compatible:
adb install -r app/build/outputs/apk/release/app-release.apk
```

Si el dispositivo ya tiene la misma app instalada en **debug** con otra firma, Android puede rechazar la release por «firma incompatible»; en un entorno de prueba puede ser necesario desinstalar la versión anterior (eso borra sus datos locales).

Prueba mínima una vez instalada, **abriendo desde el launcher, no desde Run**:

| Área | Qué comprobar |
|---|---|
| Inicio | Abre desde el launcher, sin cerrarse. |
| Portal y navegación | Las dos tarjetas y el recorrido de los dos módulos. |
| Formularios | Caso válido e inválido con validaciones visibles. |
| Room | Guardar, cerrar/reabrir y consultar; persistencia correcta. |
| REST/Retrofit | «Documentos en línea» contra el backend real: Cargando → Datos, o error controlado con Reintentar. |
| Estados de error | Sin red o backend apagado: mensaje claro, sin crash. |
| Recursos nativos | Cámara/recordatorios según corresponda. |

Dejar registro de: ruta del APK, captura de instalación, app abierta desde el dispositivo, al menos tres funciones principales, resultado de pruebas y confirmación de que keystore y contraseñas no se publicaron.

## 6. Red en la release (guía Semana 15, sección 16)

- `localhost` dentro del teléfono o emulador **no es el PC**: es el propio dispositivo. En el emulador usar `10.0.2.2`; en un celular/otro PC, la IP LAN de quien corre el backend.
- Preferir **HTTPS** cuando sea posible: no exige modificar la whitelist de cleartext y evita debilitar la seguridad de red.
- Si se usa **HTTP a una IP LAN**, agregar esa IP al `domain-config` de `app/src/main/res/xml/network_security_config.xml` y definir `api.base.url` en `local.properties`. **No** poner `cleartextTrafficPermitted="true"` en `base-config`.
- Los estados Cargando/Datos/Error se conservan en la release: la firma no reemplaza el manejo de errores.

Detalle completo del backend y de la configuración de red: [BACKEND_FASTAPI_POSTGRES.md](BACKEND_FASTAPI_POSTGRES.md). Para esta actividad académica el artefacto requerido es el **APK**; el AAB queda solo como concepto de publicación.
