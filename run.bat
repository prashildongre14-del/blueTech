@echo off
TITLE BlueTech Engineer - Flask App
color 0A

echo.
echo  ============================================
echo   BlueTech Engineer - Solar Management App
echo  ============================================
echo.

:: Find Python - check common locations
set PYTHON_EXE=
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python310\python.exe

:: Also try system-wide
if "%PYTHON_EXE%"=="" (
  where python >nul 2>&1 && set PYTHON_EXE=python
)

if "%PYTHON_EXE%"=="" (
  echo [ERROR] Python not found! Please install Python 3.10+ from https://www.python.org/downloads/
  pause
  exit /b 1
)

echo [OK] Using Python: %PYTHON_EXE%

:: Check if virtual environment exists
IF NOT EXIST "venv\Scripts\python.exe" (
    echo [*] Creating virtual environment...
    "%PYTHON_EXE%" -m venv venv
    IF ERRORLEVEL 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created.
)

:: Activate the virtual environment
echo [*] Activating virtual environment...
call venv\Scripts\activate.bat

:: Install/update requirements
echo [*] Installing dependencies (may take a minute first time)...
pip install -r requirements.txt --quiet

IF ERRORLEVEL 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo [OK] All dependencies installed!
echo.
echo  Starting Flask server...
echo.
echo  Open your browser at:  http://localhost:5000
echo.
echo  Admin Login:
echo    Email:    admin@bluetech.com
echo    Password: Admin@1234
echo.
echo  Press Ctrl+C to stop the server.
echo.

:: Open browser after a short delay (3 seconds for Flask to start)
start "" cmd /c "timeout /t 3 /nobreak >nul && start http://localhost:5000"

venv\Scripts\python.exe app.py
pause
