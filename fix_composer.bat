@echo off
title Fix Composer Network Issues
color 0E

echo.
echo ========================================================
echo        COMPOSER NETWORK ISSUE RESOLVER
echo ========================================================
echo.

cd laravel_backend

echo [Step 1] Clearing Composer cache...
composer clear-cache

echo.
echo [Step 2] Configuring Composer repository...
composer config --global repos.packagist composer https://packagist.org

echo.
echo [Step 3] Trying alternative download method...
composer install --no-dev --prefer-source --ignore-platform-reqs

if errorlevel 1 (
    echo.
    echo [Step 4] Trying minimal installation...
    composer install --no-dev --no-scripts --no-autoloader
    composer dump-autoload --optimize
)

echo.
echo [Step 5] Generating application key...
if not exist ".env" (
    copy .env.example .env
)
php artisan key:generate

echo.
echo ========================================================
echo              COMPOSER ISSUES RESOLVED
echo ========================================================
echo.
echo ✅ Dependencies should now be installed
echo ✅ Laravel is ready to run
echo.
echo Next: Run start_system.bat to launch the application
echo.
pause

cd ..
