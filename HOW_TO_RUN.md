# 🚀 Quick Start Guide - How to Run the AI Inspection System

## Prerequisites Check ✅

### 1. **Install Required Software**

#### **PHP 8.1+ (Required for Laravel)**
```powershell
# Download and install PHP 8.1+ from https://www.php.net/downloads
# Or use XAMPP which includes PHP
# Download XAMPP from https://www.apachefriends.org/download.html
```

#### **Python 3.9+ (Required for AI Service)**
```powershell
# Download Python from https://www.python.org/downloads/
# Make sure to check "Add Python to PATH" during installation
python --version  # Should show 3.9+
```

#### **Composer (PHP Package Manager)**
```powershell
# Download from https://getcomposer.org/download/
composer --version  # Should show version
```

#### **MySQL/MariaDB (Database)**
```powershell
# Option 1: Use XAMPP (includes MySQL)
# Option 2: Install MySQL separately from https://dev.mysql.com/downloads/mysql/
```

## 🏃‍♂️ Step-by-Step Running Instructions

### **Step 1: Open Command Prompt/PowerShell**
```powershell
# Navigate to your project directory
cd c:\xampp\htdocs\dashboard-inspection-system-main
```

### **Step 2: Set Up Laravel Backend**
```powershell
# Navigate to Laravel backend
cd laravel_backend

# ✅ COMPLETED: Install PHP dependencies (with network error handling)
# ✅ COMPLETED: composer install --prefer-source --no-dev --ignore-platform-reqs

# ✅ COMPLETED: Create environment file
# ✅ COMPLETED: copy .env.example .env

# ✅ COMPLETED: Generate application key
# ✅ COMPLETED: php artisan key:generate

# Configure database in .env file
# Edit .env file with your database settings:
```

**Edit `.env` file with these settings:**
```env
APP_NAME="AI Inspection System"
APP_ENV=local
APP_DEBUG=true
APP_URL=http://localhost:8000

DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=inspection_system
DB_USERNAME=root
DB_PASSWORD=

# AI Service Configuration
AI_SERVICE_URL=http://localhost:5000
```

```powershell
# ⚠️ NEXT STEPS: Run database migrations (after creating database)
php artisan migrate

# Create storage symlink
php artisan storage:link

# Go back to main directory
cd ..
```

### **Step 3: Set Up Python AI Service**
```powershell
# Navigate to Python AI service
cd python_ai_service

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Go back to main directory
cd ..
```

### **Step 4: Start the Database**
If using XAMPP:
1. Open XAMPP Control Panel
2. Start **Apache** and **MySQL** services
3. Create database named `inspection_system` in phpMyAdmin

### **Step 5: Start the Services**

#### **Terminal 1 - Laravel Backend**
```powershell
cd laravel_backend
php artisan serve --host=0.0.0.0 --port=8000
```

#### **Terminal 2 - Python AI Service**
```powershell
cd python_ai_service
venv\Scripts\activate
python app.py
```

### **Step 6: Access the System**
- **Engineer Dashboard**: http://localhost:8000/ai-engineer-dashboard.html
- **Client Dashboard**: http://localhost:8000/client-dashboard.html  
- **API Health Check**: http://localhost:8000/api/health
- **AI Service Health**: http://localhost:5000/health

## 🎯 Quick Test

1. **Open Engineer Dashboard**: http://localhost:8000/ai-engineer-dashboard.html
2. **Fill Project Info**: Add project name, engineer name, date
3. **Upload Images**: Drag and drop images in any category
4. **Generate Report**: Click "إنشاء التقرير الذكي" (Generate AI Report)
5. **View Results**: See AI analysis results with defects and costs

## 📁 What Each File Does

### **Frontend Files**
- `ai-engineer-dashboard.html` - Main AI-powered engineer interface
- `client-dashboard.html` - Client report viewing dashboard
- `engineer-inspection-dashboard.html` - Original inspection interface
- `index.html` - System home page

### **Backend Files**
- `laravel_backend/` - PHP Laravel API server
- `python_ai_service/` - Python AI analysis service
- `database/migrations/` - Database structure

## 🛠️ Troubleshooting Common Issues

### **Issue 0: "curl error 56" or "Connection was reset" during composer install**
**Solution**: Network/firewall issue with Composer downloads
```powershell
# Try method 1: Install with different flags
composer install --no-dev --ignore-platform-reqs --prefer-source

# Try method 2: Configure Composer to use different repository
composer config --global repos.packagist composer https://packagist.org
composer install --no-dev

# Try method 3: Clear Composer cache and retry
composer clear-cache
composer install --no-dev --optimize-autoloader

# Try method 4: Use minimal installation
composer install --no-dev --no-scripts --no-autoloader
composer dump-autoload
```

### **Issue 1: "php artisan command not found"**
**Solution**: Install PHP and add to PATH, or use XAMPP

### **Issue 2: "python command not found"**  
**Solution**: Install Python 3.9+ and check "Add to PATH"

### **Issue 3: "Database connection failed"**
**Solution**: 
1. Start MySQL/XAMPP
2. Create database `inspection_system`
3. Check `.env` database settings

### **Issue 4: "AI service not responding"**
**Solution**:
1. Check Python virtual environment is activated
2. Install requirements: `pip install -r requirements.txt`
3. Check port 5000 is not in use

### **Issue 5: "Images not uploading"**
**Solution**:
1. Check Laravel storage permissions
2. Run `php artisan storage:link`
3. Ensure uploads directory exists

## 🔥 Quick Start Script (Windows)

Save this as `start_system.bat`:
```batch
@echo off
echo Starting AI-Powered Inspection System...

REM Start Laravel backend
echo Starting Laravel backend...
cd laravel_backend
start "Laravel Backend" cmd /k "php artisan serve --host=0.0.0.0 --port=8000"
cd ..

REM Wait a moment
timeout /t 3

REM Start Python AI service
echo Starting Python AI service...
cd python_ai_service
start "Python AI Service" cmd /k "venv\Scripts\activate && python app.py"
cd ..

echo.
echo System is starting up...
echo Laravel Backend: http://localhost:8000
echo Python AI Service: http://localhost:5000
echo.
echo Engineer Dashboard: http://localhost:8000/ai-engineer-dashboard.html
echo Client Dashboard: http://localhost:8000/client-dashboard.html
echo.
pause
```

## 📊 System Status Check

### **Check Laravel Backend**
```powershell
curl http://localhost:8000/api/health
```

### **Check Python AI Service**
```powershell
curl http://localhost:5000/health
```

### **Check Database Connection**
```powershell
cd laravel_backend
php artisan tinker
# In tinker: DB::connection()->getPdo();
```

## 🎉 Success! Your System is Running

When everything is working, you should see:
- Laravel backend running on http://localhost:8000
- Python AI service running on http://localhost:5000
- Engineer dashboard accessible and functional
- Image upload and AI analysis working
- Database storing inspection data

## 📞 Need Help?

If you encounter issues:
1. Check the error messages carefully
2. Ensure all prerequisites are installed
3. Verify ports 8000 and 5000 are available
4. Check database connection
5. Look at the logs in Laravel and Python services

**The system is ready to revolutionize your construction inspections with AI! 🚀**
