@echo off
echo =======================================================
echo    AI-Powered Inspection System - Complete Setup
echo =======================================================
echo.

echo Step 1: Starting XAMPP MySQL service...
echo Please make sure XAMPP is running with MySQL service started
echo Press any key when XAMPP MySQL is running...
pause

echo.
echo Step 2: Creating database...
echo Please create a database named 'inspection_system' in phpMyAdmin
echo 1. Open http://localhost/phpmyadmin in your browser
echo 2. Click "New" on the left sidebar
echo 3. Enter database name: inspection_system
echo 4. Click "Create"
echo Press any key when database is created...
pause

echo.
echo Step 3: Running database migrations...
php artisan migrate --force

echo.
echo Step 4: Creating storage symlink...
php artisan storage:link

echo.
echo Step 5: Setting up Python AI service...
cd ..\python_ai_service

echo Creating Python virtual environment...
python -m venv venv

echo Activating virtual environment and installing packages...
call venv\Scripts\activate.bat && pip install -r requirements.txt

cd ..\laravel_backend

echo.
echo =======================================================
echo                Setup Complete! 🚀
echo =======================================================
echo.
echo Your AI-Powered Inspection System is ready!
echo.
echo To start the system:
echo 1. Run start_system.bat (in the main directory)
echo 2. Or manually start both services:
echo    - Laravel: php artisan serve
echo    - Python AI: python app.py (in python_ai_service folder)
echo.
echo Access URLs:
echo - Engineer Dashboard: http://localhost:8000/ai-engineer-dashboard.html
echo - Client Dashboard: http://localhost:8000/client-dashboard.html
echo.
pause
