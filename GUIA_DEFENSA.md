# 🎓 GUÍA RÁPIDA Y RESUMEN PARA LA DEFENSA DE PROYECTO

---

## 1. ESTADOS DE LA INTERFAZ (UI STATE)
**Archivo clave:** `app/src/main/java/com/example/gestiondocumental/model/DocumentosRemotosUiState.kt`
- **Cargando (`Cargando`):** Muestra el indicador de progreso (`CircularProgressIndicator`).
- **Datos (`Datos`):** Muestra la lista de documentos (`LazyColumn`) recibida de la API.
- **Error (`Error`):** Muestra un mensaje amigable al usuario cuando falla la conexión.

---

## 2. SERVIDORES Y CONEXIÓN A LA API
- **Archivo de configuración:** `app/src/main/java/com/example/gestiondocumental/data/remote/ApiConfig.kt`
- **Servidor simulado (Python):** `tools/mock_api/server.py`
- **Datos JSON de prueba:** `tools/mock_api/documentos.json`

### Comandos de ejecución:
- **Iniciar servidor Mock:**
  ```bash
  python3 tools/mock_api/server.py
  ```
- **Redirección de puerto para celular físico (USB):**
  ```bash
  ~/Android/Sdk/platform-tools/adb reverse tcp:8000 tcp:8000
  ```
- **Dirección IP del Emulador Android:** `http://10.0.2.2:8000/`

---

## 3. PRUEBAS UNITARIAS E INSTRUMENTADAS
- **Pruebas Unitarias (`src/test`):**
  - Se ejecutan en la **JVM de la PC** (ultra rápidas).
  - Prueban lógica de negocio pura: validación de formularios (`ValidadoresTest.kt`), permisos por rol (`PermisosTest.kt`).
  - Total: 104 pruebas unitarias pasando en verde (🟢).
- **Pruebas Instrumentadas (`src/androidTest`):**
  - Se ejecutan dentro del **dispositivo o emulador de Android**.
  - Prueban interacción con la base de datos Room (`SembradorInstrumentedTest.kt`) e interfaz gráfica.

### Conceptos clave:
- **Assert:** Compara el resultado esperado con el resultado real devuelto por la función (`assertEquals`, `assertTrue`).
- **Verde vs Rojo:** 🟢 Verde = La prueba pasó con éxito. 🔴 Rojo = La prueba falló.
- **Mock:** Objeto simulado para probar componentes sin depender de servidores o bases de datos reales (`MockWebServer`).

---

## 4. APK FIRMADO (DEBUG vs RELEASE)
- **Debug:** Para pruebas locales durante el desarrollo. Android Studio la firma con una clave genérica temporal.
- **Release:** Versión optimizada final. Requiere una firma digital propia.
- **Firma Digital / Keystore (`.jks`):** Garantiza la identidad del desarrollador y la autenticidad del APK.
- **Alias:** Nombre de la clave dentro del Keystore.

---

## 5. GIT Y COMANDOS ÚTILES
- **Crear y subir a rama `develop`:**
  ```bash
  git checkout -b develop
  git push -u origin develop
  ```
- **Verificar estado e historial:**
  ```bash
  git status
  git branch
  git log --oneline -n 5
  ```

---

## 6. TABLA DE MODIFICACIONES EN VIVO DURANTE LA DEFENSA

| Si el profesor pide: | Archivo a modificar | Qué cambiar |
| :--- | :--- | :--- |
| Modificar una validación | `model/Validadores.kt` | Cambiar la regla de `esEmailValido` o `esClaveValida` |
| Cambiar una condición de permisos | `model/Permisos.kt` | Cambiar un `Rol.RRHH` por `Rol.FUNCIONARIO` |
| Cambiar el endpoint de la API | `data/remote/ApiConfig.kt` | Cambiar `ENDPOINT_DOCUMENTOS = "documentos"` |
| Cambiar un texto de la pantalla | `ui/screens/DocumentosRemotosScreen.kt` | Cambiar el título o textos mostrados en pantalla |
| Agregar un documento en la API | `tools/mock_api/documentos.json` | Agregar un nuevo objeto JSON y recargar la app |

---
¡Mucho éxito en tu defensa! 🚀
