@echo off
REM KGP-Twin Omniverse Setup Script
REM Run this as Administrator

echo ================================================
echo   KGP-Twin Omniverse Setup
echo ================================================
echo.

REM Check if Git is installed
where git >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Git is not installed.
    echo Download from: https://git-scm.com/download/win
    pause
    exit /b 1
)

REM Check if Python is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/5] Checking Git LFS...
git lfs version >nul 2>nul
if %errorlevel% neq 0 (
    echo Git LFS not found. Installing...
    echo Download from: https://git-lfs.com/
    echo After installing, run this script again.
    start https://git-lfs.com/
    pause
    exit /b 1
)

echo [2/5] Installing Python dependencies...
pip install websocket-client numpy

echo [3/5] Cloning Kit App Template...
cd C:\Users\User\Desktop
if exist kit-app-template (
    echo Kit App Template already exists, skipping...
) else (
    git clone https://github.com/NVIDIA-Omniverse/kit-app-template.git
)

cd kit-app-template

echo [4/5] Checking out latest release...
git checkout release/106.0.0 2>nul || echo Using default branch

echo [5/5] Downloading Kit SDK (this will take 10-20 minutes)...
echo Please wait - downloading ~10GB of files
python fetch_repo_deps.py

echo.
echo ================================================
echo   Setup Complete!
echo ================================================
echo.
echo Next steps:
echo 1. Build USD Composer:
echo    .\build_app.bat omni.app.create
echo.
echo 2. Launch Omniverse:
echo    cd _build\release\omni.app.create
echo    .\omni.app.create.bat
echo.
echo 3. In USD Composer: Window > Script Editor
echo    Paste: C:\Users\User\Desktop\kgp-twin\script_editor_websocket.py
echo.
pause
