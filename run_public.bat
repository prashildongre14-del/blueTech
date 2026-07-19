@echo off
TITLE BlueTech Engineer - PUBLIC SHARE (ngrok)
color 0B

echo.
echo  =====================================================
echo   BlueTech Engineer - PUBLIC SHARING MODE
echo   Customers can access from ANY device worldwide!
echo  =====================================================
echo.

:: ── Step 1: Activate virtual environment ─────────────────────────────────────
IF NOT EXIST "venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found. Please run run.bat first.
    pause
    exit /b 1
)
call venv\Scripts\activate.bat

:: ── Step 2: Install pyngrok if not already installed ─────────────────────────
echo [*] Checking ngrok installation...
venv\Scripts\python.exe -c "import pyngrok" 2>nul
IF ERRORLEVEL 1 (
    echo [*] Installing pyngrok (one-time setup)...
    pip install pyngrok --quiet
    IF ERRORLEVEL 1 (
        echo [ERROR] Failed to install pyngrok. Check internet connection.
        pause
        exit /b 1
    )
    echo [OK] pyngrok installed.
) ELSE (
    echo [OK] pyngrok ready.
)

:: ── Step 3: Check for authtoken ───────────────────────────────────────────────
echo.
echo  NOTE: For a stable public URL, you need a FREE ngrok account.
echo  Sign up at: https://dashboard.ngrok.com/signup (takes 30 seconds)
echo  Then run:   ngrok config add-authtoken YOUR_TOKEN_HERE
echo.
echo  Without a token, ngrok still works but may show a browser warning page.
echo.

:: ── Step 4: Launch Flask + ngrok tunnel together ──────────────────────────────
echo [*] Starting Flask server + ngrok tunnel...
echo.
venv\Scripts\python.exe run_public.py

pause
