@echo off
title AI-Powered Inspection System Startup
color 0A

echo.
echo ========================================================
echo    AI-POWERED CONSTRUCTION INSPECTION SYSTEM
echo    نظام الفحص الهندسي الذكي المدعوم بالذكاء الاصطناعي
echo ========================================================
echo.

REM Check if we're in the right directory
if not exist "laravel_backend" (
    echo ERROR: Please run this script from the main project directory
    echo Expected directory: dashboard-inspection-system-main
    pause
    exit /b 1
)

REM Start Laravel backend
echo [1/3] Starting Laravel Backend Server...
cd laravel_backend
start "Laravel Backend - AI Inspection System" cmd /k "echo Starting Laravel API Server... && php artisan serve --host=0.0.0.0 --port=8000"
cd ..

REM Wait for Laravel to start
echo Waiting 5 seconds for Laravel to initialize...
timeout /t 5 /nobreak >nul

REM Start Python AI service
echo [2/3] Starting Python AI Service...
cd python_ai_service
start "Python AI Service - Defect Detection" cmd /k "echo Starting AI Analysis Service... && venv\Scripts\activate && python app.py"
cd ..

REM Wait for AI service to start
echo Waiting 5 seconds for AI service to initialize...
timeout /t 5 /nobreak >nul

echo [3/3] System Started Successfully!
echo.
echo ========================================================
echo                    SYSTEM READY
echo ========================================================
echo.
echo 🌐 WEB INTERFACES:
echo   Engineer Dashboard: http://localhost:8000/ai-engineer-dashboard.html
echo   Client Dashboard:   http://localhost:8000/client-dashboard.html
echo   System Home:        http://localhost:8000/index.html
echo.
echo 🔧 API ENDPOINTS:
echo   Laravel API Health: http://localhost:8000/api/health
echo   AI Service Health:  http://localhost:5000/health
echo.
echo 📊 SERVICES RUNNING:
echo   Laravel Backend:    Port 8000
echo   Python AI Service:  Port 5000
echo.
echo ========================================================
echo.
echo ✅ Ready for AI-powered construction inspections!
echo    Upload images and get instant defect analysis
echo    Generate professional reports automatically
echo    Saudi Building Code compliance included
echo.
echo Press any key to open the Engineer Dashboard...
pause >nul

REM Open the main dashboard
start http://localhost:8000/ai-engineer-dashboard.html

echo.
echo 🎉 AI Inspection System is now running!
echo.
echo To stop the system:
echo   1. Close the Laravel Backend window
echo   2. Close the Python AI Service window
echo   3. Or press Ctrl+C in each terminal
echo.
pause
