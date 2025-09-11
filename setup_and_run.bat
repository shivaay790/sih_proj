@echo off
echo 🚀 COMPLETE SETUP AND RUN SCRIPT
echo ================================================
echo This script will:
echo 1. Install all Python dependencies (including Selenium)
echo 2. Install spaCy model
echo 3. Install Node.js dependencies
echo 4. Start all servers
echo.
echo Press any key to continue...
pause

echo.
echo 📦 STEP 1: Installing Python Dependencies...
echo ================================================
cd backend
echo Activating virtual environment...
call venv\Scripts\activate
echo Installing requirements...
pip install -r requirements.txt
echo.

echo 📦 STEP 2: Installing spaCy Model...
echo ================================================
python -m spacy download en_core_web_sm
echo.

echo 📦 STEP 3: Installing Node.js Dependencies...
echo ================================================
cd ..\frontend
echo Installing npm packages...
npm install
echo.

echo 🚀 STEP 4: Starting All Servers...
echo ================================================
cd ..
echo Starting Bot API Server...
start "Bot API" cmd /k "cd backend && venv\Scripts\activate && python start_bot.py"

timeout /t 3 /nobreak >nul

echo Starting Main Backend Server (with Selenium)...
start "Main Backend" cmd /k "cd backend && venv\Scripts\activate && python main.py"

timeout /t 3 /nobreak >nul

echo Starting Frontend Server...
start "Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ✅ ALL SETUP COMPLETE AND SERVERS STARTING!
echo ================================================
echo.
echo 🌐 Access URLs:
echo - Main Application: http://localhost:3000
echo - Bot Interface: http://localhost:3000/bot
echo - API Documentation: http://localhost:8000/docs
echo - Bot API Documentation: http://localhost:8001/docs
echo.
echo 🔧 Features Available:
echo - ✅ Selenium Web Scraping (4 Government Sites)
echo - ✅ Resume Parsing & Skill Extraction
echo - ✅ AI-Powered Question Generation
echo - ✅ Government-Style UI
echo - ✅ Help & Dispute Bot
echo.
echo 📋 Government Sites Being Scraped:
echo - SWAYAM (swayam.gov.in)
echo - Skill India Digital (skillindiadigital.gov.in)
echo - National Digital Library (ndl.gov.in)
echo - NPTEL (nptel.ac.in)
echo.
echo Press any key to exit this launcher...
pause
