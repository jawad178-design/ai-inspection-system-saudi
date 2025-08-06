# ✅ Pre-Launch Checklist

## Before Running the System

### 📋 Prerequisites Installation
- [ ] **XAMPP installed** (includes PHP, MySQL, Apache)
  - Download: https://www.apachefriends.org/download.html
- [ ] **Python 3.9+ installed** 
  - Download: https://www.python.org/downloads/
  - ⚠️ **Important**: Check "Add Python to PATH" during installation
- [ ] **Composer installed** (PHP package manager)
  - Download: https://getcomposer.org/download/

### 🗄️ Database Setup
- [ ] **XAMPP started** (Apache + MySQL services running)
- [ ] **Database created** named `inspection_system` in phpMyAdmin
- [ ] **Laravel .env file configured** with database credentials

### 🔧 System Setup
- [ ] **Run setup.bat** to install dependencies
- [ ] **Laravel migrations run** (`php artisan migrate`)
- [ ] **Python virtual environment created** and activated

## Running the System

### 🚀 Quick Start (Recommended)
1. **Double-click `start_system.bat`**
2. **Wait for both services to start**
3. **Open Engineer Dashboard**: http://localhost:8000/ai-engineer-dashboard.html

### 🔍 Manual Start (Advanced)
1. **Terminal 1**: Laravel Backend
   ```cmd
   cd laravel_backend
   php artisan serve --host=0.0.0.0 --port=8000
   ```

2. **Terminal 2**: Python AI Service
   ```cmd
   cd python_ai_service
   venv\Scripts\activate
   python app.py
   ```

## System Health Check

### ✅ Verify Everything is Working
- [ ] **Laravel API**: http://localhost:8000/api/health
- [ ] **Python AI Service**: http://localhost:5000/health  
- [ ] **Engineer Dashboard**: http://localhost:8000/ai-engineer-dashboard.html
- [ ] **Client Dashboard**: http://localhost:8000/client-dashboard.html

### 🧪 Quick Test
1. **Open Engineer Dashboard**
2. **Fill project information** (name, engineer, date)
3. **Upload a test image** in any category
4. **Click "إنشاء التقرير الذكي"** (Generate AI Report)
5. **Verify AI analysis appears** with defects and recommendations

## Common Issues & Solutions

### ❌ "PHP not found"
- **Solution**: Install XAMPP or add PHP to Windows PATH

### ❌ "Python not found"  
- **Solution**: Reinstall Python with "Add to PATH" checked

### ❌ "Database connection failed"
- **Solution**: Start XAMPP MySQL service and create `inspection_system` database

### ❌ "AI service not responding"
- **Solution**: Check Python virtual environment is activated and dependencies installed

### ❌ "Port already in use"
- **Solution**: Change ports in Laravel (.env) or Python (app.py) configuration

## Success Indicators

### 🎉 System Ready When You See:
- ✅ Laravel serving on http://localhost:8000
- ✅ Python AI service running on http://localhost:5000
- ✅ Both health endpoints responding
- ✅ Engineer dashboard loads without errors
- ✅ Image upload and AI analysis working

## Next Steps After Setup

1. **Test with real construction images**
2. **Explore all 12 inspection categories**
3. **Generate professional PDF reports**
4. **Review Saudi Building Code compliance features**
5. **Train team members on the interface**

---

**🎯 Goal**: Transform construction inspections with AI-powered defect detection and automated reporting!

**📞 Need Help?** Check the error messages in the terminal windows for specific issues.
