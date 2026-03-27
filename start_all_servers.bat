@echo off
echo 🎯 Starting All Servers for Government Internship System
echo ========================================================
echo.
echo This will start:
echo - Bot API Server (Port 8001)
echo - Main Backend Server (Port 8000) 
echo - Frontend Development Server (Port 3000)
echo.
echo Press any key to continue...
pause

echo.
echo Starting Bot API Server...
start "Bot API" cmd /k "cd backend && python start_bot.py"

timeout /t 3 /nobreak >nul

echo Starting Main Backend Server...
start "Main Backend" cmd /k "cd backend && call venv\Scripts\activate && uvicorn api_main:app --reload --port 8000"

timeout /t 3 /nobreak >nul

echo Starting Frontend Server...
start "Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ✅ All servers are starting up!
echo.
echo Access URLs:
echo - Main Application: http://localhost:3000
echo - Bot Interface: http://localhost:3000/bot
echo - API Documentation: http://localhost:8000/docs
echo - Bot API Documentation: http://localhost:8001/docs
echo.
echo Press any key to exit this launcher...
pause

