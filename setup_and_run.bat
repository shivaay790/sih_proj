@echo off
setlocal enabledelayedexpansion

REM Safety net only. The real fix is backend/console_encoding.py, imported
REM first by every entrypoint. This covers an entrypoint added later that
REM forgets that import. PYTHONUTF8 is preferred over PYTHONIOENCODING
REM because full UTF-8 mode also fixes the default encoding of open().
set "PYTHONUTF8=1"

echo ===================================================
echo   InternSathi - All-in-One Launcher & Setup
echo ===================================================
echo.

cd /d "%~dp0"

:: Step 1: Check and setup Python Virtual Environment
echo [1/4] Checking Python Virtual Environment...
if not exist "backend\venv" (
    echo [*] Creating virtual environment in backend\venv...
    python -m venv backend\venv
    if errorlevel 1 (
        echo [!] Failed to create virtual environment. Please ensure Python is installed and added to PATH.
        pause
        exit /b 1
    )
)

:: Step 2: Install Python dependencies
echo [2/4] Checking & Installing Python Dependencies...
call backend\venv\Scripts\activate.bat
python -m pip install --upgrade pip --quiet
pip install -r backend\requirements.txt --quiet
python -m spacy download en_core_web_sm --quiet

:: Step 3: Install Frontend Dependencies
echo [3/4] Checking Frontend Dependencies...
if not exist "frontend\node_modules" (
    echo [*] Installing Node.js packages...
    cd frontend
    call npm install
    cd ..
)

:: Step 4: Start All Services
echo [4/4] Starting InternSathi Servers...
echo.

:: Start Main Backend API (Port 8000)
echo [*] Launching Main Backend API on http://localhost:8000...
start "InternSathi - Main Backend API (Port 8000)" cmd /k "cd /d "%~dp0backend" && call venv\Scripts\activate.bat && python api_main.py"

:: Wait 2 seconds
timeout /t 2 /nobreak >nul

:: Start Bot & Dispute API (Port 8001)
echo [*] Launching Bot & Dispute API on http://localhost:8001...
start "InternSathi - Bot API (Port 8001)" cmd /k "cd /d "%~dp0backend" && call venv\Scripts\activate.bat && python bot_api.py"

:: Wait 2 seconds
timeout /t 2 /nobreak >nul

:: Start Frontend (Port 5173)
echo [*] Launching Frontend UI on http://localhost:5173...
start "InternSathi - Frontend UI" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo ===================================================
echo   All Services Successfully Launched!
echo ===================================================
echo.
echo   * Frontend Web App:     http://localhost:5173
echo   * Main Backend API:     http://localhost:8000
echo   * Backend Docs (Swagger): http://localhost:8000/docs
echo   * Bot Service API:      http://localhost:8001
echo   * Bot Docs (Swagger):   http://localhost:8001/docs
echo.
echo ===================================================
echo   Press any key to close this launcher window.
echo   (Servers will continue running in their windows)
echo ===================================================
pause >nul
