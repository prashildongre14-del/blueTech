@echo off
TITLE BlueTech - GitHub Setup Helper
color 0A

echo.
echo  ================================================
echo   BlueTech Engineer - GitHub + Render Setup
echo  ================================================
echo.
echo  This script initializes Git and pushes your code
echo  to GitHub for deployment on Render.
echo.
echo  BEFORE RUNNING:
echo  1. Create a GitHub account at https://github.com
echo  2. Create a NEW empty repository on GitHub
echo  3. Copy the repository URL (e.g. https://github.com/yourname/bluetech)
echo.
set /p REPO_URL="  Paste your GitHub repository URL here: "

if "%REPO_URL%"=="" (
    echo [ERROR] No URL provided. Exiting.
    pause
    exit /b 1
)

echo.
echo [*] Initializing Git...
git init
git add .
git commit -m "Initial commit: BlueTech Engineer app"

echo.
echo [*] Connecting to GitHub...
git remote add origin "%REPO_URL%"
git branch -M main
git push -u origin main

IF ERRORLEVEL 1 (
    echo.
    echo [ERROR] Push failed. Make sure:
    echo   1. Git is installed (https://git-scm.com/download/win)
    echo   2. You are logged into GitHub in your browser
    echo   3. The repository URL is correct
    echo.
) ELSE (
    echo.
    echo  ================================================
    echo   SUCCESS! Code is on GitHub.
    echo  ================================================
    echo.
    echo  NEXT STEPS - Deploy on Render (FREE):
    echo.
    echo  1. Go to: https://render.com
    echo  2. Sign in with your GitHub account
    echo  3. Click "New +" → "Web Service"
    echo  4. Select your repository: %REPO_URL%
    echo  5. Render detects render.yaml automatically!
    echo  6. Click "Apply" — deployment starts automatically
    echo.
    echo  Your app will be live at:
    echo    https://bluetech-engineer.onrender.com
    echo.
    echo  (or a similar URL shown in your Render dashboard)
    echo.
    start https://render.com/deploy
)

pause
