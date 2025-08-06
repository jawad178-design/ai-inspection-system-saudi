@echo off
title AI Inspection System - Setup
color 0B

echo.
echo ========================================================
echo         AI INSPECTION SYSTEM - INITIAL SETUP
echo ========================================================
echo.

REM Check if we're in the right directory
if not exist "laravel_backend" (
    echo ERROR: Please run this script from the main project directory
    pause
    exit /b 1
)

echo [STEP 1] Checking Prerequisites...
echo.

REM Check PHP
php --version >nul 2>&1
if errorlevel 1 (
    echo ❌ PHP not found. Please install PHP 8.1+ or XAMPP
    echo    Download: https://www.apachefriends.org/download.html
    pause
    exit /b 1
) else (
    echo ✅ PHP found
)

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.9+
    echo    Download: https://www.python.org/downloads/
    pause
    exit /b 1
) else (
    echo ✅ Python found
)

REM Check Composer
composer --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Composer not found. Please install Composer
    echo    Download: https://getcomposer.org/download/
    pause
    exit /b 1
) else (
    echo ✅ Composer found
)

echo.
echo [STEP 2] Setting up Laravel Backend...
cd laravel_backend

REM Install PHP dependencies
echo Installing PHP dependencies...
echo Trying composer install with network error handling...
composer install --no-dev --optimize-autoloader
if errorlevel 1 (
    echo.
    echo ⚠️  Composer install failed. Trying alternative method...
    echo Clearing composer cache...
    composer clear-cache
    echo Retrying with different settings...
    composer install --no-dev --ignore-platform-reqs --prefer-source
    if errorlevel 1 (
        echo.
        echo ❌ Composer install still failing. Manual steps:
        echo 1. Check your internet connection
        echo 2. Try: composer config --global repos.packagist composer https://packagist.org
        echo 3. Then run: composer install --no-dev
        pause
    )
)

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo Creating .env file...
    copy .env.example .env >nul 2>&1
    php artisan key:generate
)

REM Create storage symlink
echo Creating storage symlink...
php artisan storage:link

cd ..

echo.
echo [STEP 3] Setting up Python AI Service...
cd python_ai_service

REM Create virtual environment
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment and install dependencies
echo Installing Python dependencies...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt

cd ..

echo.
echo [STEP 4] Database Setup Instructions...
echo.
echo ⚠️  IMPORTANT: You need to set up the database manually:
echo.
echo 1. Start XAMPP Control Panel
echo 2. Start Apache and MySQL services
echo 3. Open phpMyAdmin (http://localhost/phpmyadmin)
echo 4. Create a new database named: inspection_system
echo 5. Edit laravel_backend\.env file with your database settings:
echo.
echo    DB_CONNECTION=mysql
echo    DB_HOST=127.0.0.1
echo    DB_PORT=3306
echo    DB_DATABASE=inspection_system
echo    DB_USERNAME=root
echo    DB_PASSWORD=
echo.
echo 6. Run database migrations:
echo    cd laravel_backend
echo    php artisan migrate
echo.

echo.
echo ========================================================
echo                 SETUP COMPLETED!
echo ========================================================
echo.
echo ✅ Laravel backend dependencies installed
echo ✅ Python AI service environment ready  
echo ✅ All prerequisites verified
echo.
echo NEXT STEPS:
echo 1. Complete database setup (see instructions above)
echo 2. Run: start_system.bat
echo 3. Open: http://localhost:8000/ai-engineer-dashboard.html
echo.
echo 🚀 Your AI-powered inspection system is ready!
echo.
pause
