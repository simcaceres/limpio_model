@echo off
setlocal
cd /d "%~dp0"

echo === Backend FastAPI - demo academico limpio_model ===

if not exist ".env" (
  echo Copiando .env.example a .env ...
  copy /Y .env.example .env >nul
  echo.
  echo AVISO: .env contiene solo placeholders, no secretos reales.
  echo   Edita .env y rellena SECRET_KEY con una clave aleatoria antes de usar el backend.
  echo   Reemplaza CAMBIAR_AQUI_PASSWORD en DATABASE_URL o define POSTGRES_PASSWORD.
  echo   Si no los rellenas, config.py generara una clave temporal y los tokens se invalidaran al reiniciar.
  echo.
)

if not exist ".venv" (
  echo [1/3] Creando entorno virtual ...
  python -m venv .venv
  if errorlevel 1 goto :error
) else (
  echo [1/3] Reutilizando .venv ...
)

call .venv\Scripts\activate.bat
if errorlevel 1 goto :error

echo [2/3] Instalando dependencias ...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo [3/3] Levantando API en http://0.0.0.0:8000 ...
echo.
echo Notas de red:
echo  - Windows Firewall: permitir una regla entrante TCP 8000.
echo  - Emulador Android: http://10.0.2.2:8000/documentos
echo  - Otro PC o celular por Wi-Fi: http://IP_LAN_DE_QUIEN_CORRE_EL_BACKEND:8000/documentos
echo  - Documentacion interactiva: http://localhost:8000/docs
echo.

uvicorn app.main:app --host 0.0.0.0 --port 8000
goto :end

:error
echo ERROR: no se pudo preparar el backend. Revisa Python 3.11+ y Docker Desktop.
exit /b 1

:end
endlocal
