@echo off
setlocal

set "ROOT=%~dp0"
set "BACKEND_DIR=%ROOT%backend"
set "FRONTEND_DIR=%ROOT%frontend"
set "INSTALL_ONLY=0"

if /I "%~1"=="--install-only" set "INSTALL_ONLY=1"

pushd "%ROOT%"

echo.
echo === GitHub Health Checker: one-click start ===
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python was not found. Please install Python 3.11 or newer.
  pause
  exit /b 1
)

where node >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Node.js was not found. Please install Node.js first.
  pause
  exit /b 1
)

where npm.cmd >nul 2>nul
if errorlevel 1 (
  echo [ERROR] npm.cmd was not found. Please check your Node.js installation.
  pause
  exit /b 1
)

if not exist "%BACKEND_DIR%\.venv\Scripts\python.exe" (
  echo [1/5] Creating Python virtual environment...
  python -m venv "%BACKEND_DIR%\.venv"
  if errorlevel 1 (
    echo [ERROR] Failed to create Python virtual environment.
    pause
    exit /b 1
  )
) else (
  echo [1/5] Python virtual environment already exists.
)

echo [2/5] Installing backend dependencies...
"%BACKEND_DIR%\.venv\Scripts\python.exe" -m pip install -r "%BACKEND_DIR%\requirements.txt"
if errorlevel 1 (
  echo [ERROR] Failed to install backend dependencies.
  pause
  exit /b 1
)

if not exist "%BACKEND_DIR%\.env" (
  echo [3/5] Creating backend .env from .env.example...
  copy "%BACKEND_DIR%\.env.example" "%BACKEND_DIR%\.env" >nul
) else (
  echo [3/5] backend .env already exists. Keeping current config.
)

if not exist "%FRONTEND_DIR%\node_modules" (
  echo [4/5] Installing frontend dependencies...
  pushd "%FRONTEND_DIR%"
  if exist "package-lock.json" (
    call npm.cmd ci
  ) else (
    call npm.cmd install
  )
  if errorlevel 1 (
    popd
    echo [ERROR] Failed to install frontend dependencies.
    pause
    exit /b 1
  )
  popd
) else (
  echo [4/5] Frontend dependencies already exist.
)

if "%INSTALL_ONLY%"=="1" (
  echo.
  echo Dependencies are installed. Skipping service startup because --install-only was used.
  popd
  endlocal
  exit /b 0
)

echo [5/5] Starting backend and frontend...
start "GitHub Health Backend" cmd /k "pushd ""%BACKEND_DIR%"" && "".venv\Scripts\python.exe"" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
start "GitHub Health Frontend" cmd /k "pushd ""%FRONTEND_DIR%"" && npm.cmd run dev"

echo.
echo Services are starting in two new terminal windows:
echo - Backend:  http://127.0.0.1:8000
echo - Frontend: http://127.0.0.1:5173
echo.
echo If the browser does not open automatically, visit http://127.0.0.1:5173

timeout /t 3 >nul
start "" "http://127.0.0.1:5173"

popd
endlocal
