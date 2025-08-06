#!/bin/bash

# AI-Powered Inspection System Deployment Script
# This script sets up the entire inspection system including Laravel backend and Python AI service

set -e  # Exit on any error

echo "🚀 Starting AI-Powered Inspection System Deployment..."
echo "=================================================="

# Colors for better output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_requirements() {
    print_status "Checking system requirements..."
    
    # Check PHP
    if ! command -v php &> /dev/null; then
        print_error "PHP is not installed. Please install PHP 8.1 or higher."
        exit 1
    fi
    
    PHP_VERSION=$(php -v | head -n1 | cut -d" " -f2 | cut -d. -f1-2)
    print_status "PHP version: $PHP_VERSION"
    
    # Check Composer
    if ! command -v composer &> /dev/null; then
        print_error "Composer is not installed. Please install Composer."
        exit 1
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.9 or higher."
        exit 1
    fi
    
    PYTHON_VERSION=$(python3 --version | cut -d" " -f2)
    print_status "Python version: $PYTHON_VERSION"
    
    # Check pip
    if ! command -v pip3 &> /dev/null; then
        print_error "pip3 is not installed. Please install pip3."
        exit 1
    fi
    
    # Check Node.js (optional, for frontend build tools)
    if command -v node &> /dev/null; then
        NODE_VERSION=$(node --version)
        print_status "Node.js version: $NODE_VERSION"
    fi
    
    print_success "All requirements are satisfied!"
}

# Set up Laravel backend
setup_laravel() {
    print_status "Setting up Laravel backend..."
    
    cd laravel_backend
    
    # Install PHP dependencies
    print_status "Installing PHP dependencies..."
    composer install --no-dev --optimize-autoloader
    
    # Copy environment file
    if [ ! -f .env ]; then
        print_status "Creating .env file..."
        cp .env.example .env
        php artisan key:generate
    fi
    
    # Set up database configuration
    print_status "Configuring database..."
    read -p "Enter database host (default: localhost): " DB_HOST
    DB_HOST=${DB_HOST:-localhost}
    
    read -p "Enter database name (default: inspection_system): " DB_NAME
    DB_NAME=${DB_NAME:-inspection_system}
    
    read -p "Enter database username (default: root): " DB_USER
    DB_USER=${DB_USER:-root}
    
    read -s -p "Enter database password: " DB_PASS
    echo
    
    # Update .env file
    sed -i "s/DB_HOST=.*/DB_HOST=$DB_HOST/" .env
    sed -i "s/DB_DATABASE=.*/DB_DATABASE=$DB_NAME/" .env
    sed -i "s/DB_USERNAME=.*/DB_USERNAME=$DB_USER/" .env
    sed -i "s/DB_PASSWORD=.*/DB_PASSWORD=$DB_PASS/" .env
    
    # Run database migrations
    print_status "Running database migrations..."
    php artisan migrate --force
    
    # Create storage symlink
    print_status "Creating storage symlink..."
    php artisan storage:link
    
    # Set permissions
    print_status "Setting permissions..."
    chmod -R 775 storage bootstrap/cache
    
    # Cache configuration
    print_status "Caching configuration..."
    php artisan config:cache
    php artisan route:cache
    php artisan view:cache
    
    cd ..
    print_success "Laravel backend setup completed!"
}

# Set up Python AI service
setup_python_ai() {
    print_status "Setting up Python AI service..."
    
    cd python_ai_service
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        print_status "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    print_status "Activating virtual environment..."
    source venv/bin/activate
    
    # Upgrade pip
    print_status "Upgrading pip..."
    pip install --upgrade pip
    
    # Install Python dependencies
    print_status "Installing Python dependencies..."
    pip install -r requirements.txt
    
    # Download pre-trained models (if needed)
    print_status "Setting up AI models..."
    python -c "
import tensorflow as tf
from tensorflow.keras.applications import ResNet50
print('Downloading ResNet50 model...')
model = ResNet50(weights='imagenet', include_top=False)
print('Model downloaded successfully!')
"
    
    # Create necessary directories
    mkdir -p uploads
    mkdir -p models/saved
    mkdir -p logs
    
    # Set permissions
    chmod -R 755 uploads models logs
    
    cd ..
    print_success "Python AI service setup completed!"
}

# Set up web server configuration
setup_web_server() {
    print_status "Setting up web server configuration..."
    
    # Detect web server
    if command -v apache2 &> /dev/null || command -v httpd &> /dev/null; then
        print_status "Apache detected. Creating virtual host configuration..."
        
        # Create Apache virtual host
        cat > inspection-system.conf << EOF
<VirtualHost *:80>
    ServerName inspection-system.local
    DocumentRoot $(pwd)/laravel_backend/public
    
    <Directory $(pwd)/laravel_backend/public>
        AllowOverride All
        Require all granted
    </Directory>
    
    # PHP configuration
    <IfModule mod_php.c>
        php_value upload_max_filesize 50M
        php_value post_max_size 50M
        php_value max_execution_time 300
        php_value memory_limit 512M
    </IfModule>
    
    ErrorLog $(pwd)/logs/apache_error.log
    CustomLog $(pwd)/logs/apache_access.log combined
</VirtualHost>
EOF
        
        print_warning "Apache virtual host configuration created: inspection-system.conf"
        print_warning "Please copy this file to your Apache sites-available directory and enable it."
        
    elif command -v nginx &> /dev/null; then
        print_status "Nginx detected. Creating server block configuration..."
        
        # Create Nginx server block
        cat > inspection-system-nginx.conf << EOF
server {
    listen 80;
    server_name inspection-system.local;
    root $(pwd)/laravel_backend/public;
    index index.php index.html;
    
    # Maximum file upload size
    client_max_body_size 50M;
    
    location / {
        try_files \$uri \$uri/ /index.php?\$query_string;
    }
    
    location ~ \.php$ {
        fastcgi_pass unix:/var/run/php/php8.1-fpm.sock;
        fastcgi_index index.php;
        fastcgi_param SCRIPT_FILENAME \$document_root\$fastcgi_script_name;
        include fastcgi_params;
    }
    
    location ~ /\.ht {
        deny all;
    }
    
    # Static files caching
    location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    error_log $(pwd)/logs/nginx_error.log;
    access_log $(pwd)/logs/nginx_access.log;
}
EOF
        
        print_warning "Nginx server block configuration created: inspection-system-nginx.conf"
        print_warning "Please copy this file to your Nginx sites-available directory and enable it."
    fi
    
    # Create logs directory
    mkdir -p logs
    
    print_success "Web server configuration completed!"
}

# Create systemd service for Python AI service
create_systemd_service() {
    print_status "Creating systemd service for Python AI service..."
    
    cat > inspection-ai-service.service << EOF
[Unit]
Description=Inspection System AI Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=$(pwd)/python_ai_service
Environment=PATH=$(pwd)/python_ai_service/venv/bin
ExecStart=$(pwd)/python_ai_service/venv/bin/python app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
    
    print_warning "Systemd service file created: inspection-ai-service.service"
    print_warning "To install and start the service, run:"
    print_warning "sudo cp inspection-ai-service.service /etc/systemd/system/"
    print_warning "sudo systemctl daemon-reload"
    print_warning "sudo systemctl enable inspection-ai-service"
    print_warning "sudo systemctl start inspection-ai-service"
    
    print_success "Systemd service configuration completed!"
}

# Run tests
run_tests() {
    print_status "Running system tests..."
    
    # Test Laravel
    print_status "Testing Laravel backend..."
    cd laravel_backend
    if php artisan --version > /dev/null 2>&1; then
        print_success "Laravel is working correctly!"
    else
        print_error "Laravel test failed!"
        return 1
    fi
    cd ..
    
    # Test Python AI service
    print_status "Testing Python AI service..."
    cd python_ai_service
    source venv/bin/activate
    if python -c "import flask, tensorflow, opencv-python, PIL; print('All imports successful')" > /dev/null 2>&1; then
        print_success "Python AI service dependencies are working correctly!"
    else
        print_error "Python AI service test failed!"
        return 1
    fi
    cd ..
    
    print_success "All tests passed!"
}

# Create startup script
create_startup_script() {
    print_status "Creating startup script..."
    
    cat > start_system.sh << 'EOF'
#!/bin/bash

echo "🚀 Starting AI-Powered Inspection System..."

# Start Laravel development server
echo "Starting Laravel backend..."
cd laravel_backend
php artisan serve --host=0.0.0.0 --port=8000 &
LARAVEL_PID=$!
echo "Laravel backend started on http://localhost:8000 (PID: $LARAVEL_PID)"
cd ..

# Start Python AI service
echo "Starting Python AI service..."
cd python_ai_service
source venv/bin/activate
python app.py &
AI_PID=$!
echo "Python AI service started on http://localhost:5000 (PID: $AI_PID)"
cd ..

echo ""
echo "🎉 System is now running!"
echo "📊 Engineer Dashboard: http://localhost:8000/ai-engineer-dashboard.html"
echo "👥 Client Dashboard: http://localhost:8000/client-dashboard.html"
echo "🤖 AI Service Health: http://localhost:5000/health"
echo ""
echo "To stop the system, run: kill $LARAVEL_PID $AI_PID"
echo "Or press Ctrl+C to stop all services"

# Wait for processes
wait
EOF
    
    chmod +x start_system.sh
    print_success "Startup script created: start_system.sh"
}

# Create development environment script
create_dev_script() {
    print_status "Creating development environment script..."
    
    cat > dev_setup.sh << 'EOF'
#!/bin/bash

echo "🔧 Setting up development environment..."

# Install development dependencies
cd laravel_backend
composer install
npm install
cd ..

cd python_ai_service
source venv/bin/activate
pip install -r requirements.txt
pip install jupyter pytest flask-testing
cd ..

# Set up pre-commit hooks
if command -v pre-commit &> /dev/null; then
    pre-commit install
fi

# Create database with test data
cd laravel_backend
php artisan migrate:fresh --seed
cd ..

echo "✅ Development environment ready!"
echo "Run ./start_system.sh to start the development servers"
EOF
    
    chmod +x dev_setup.sh
    print_success "Development script created: dev_setup.sh"
}

# Main deployment function
main() {
    echo "AI-Powered Construction Inspection System"
    echo "========================================="
    echo "This script will set up the complete system including:"
    echo "• Laravel backend with PHP 8.1+"
    echo "• Python AI service with TensorFlow"
    echo "• Database migrations"
    echo "• Web server configuration"
    echo "• System services"
    echo ""
    
    read -p "Continue with deployment? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Deployment cancelled."
        exit 0
    fi
    
    # Create necessary directories
    mkdir -p logs uploads temp
    
    # Run deployment steps
    check_requirements
    setup_laravel
    setup_python_ai
    setup_web_server
    create_systemd_service
    create_startup_script
    create_dev_script
    run_tests
    
    echo ""
    echo "🎉 Deployment completed successfully!"
    echo "======================================"
    echo ""
    echo "Next steps:"
    echo "1. Configure your web server (Apache/Nginx) using the generated config files"
    echo "2. Add 'inspection-system.local' to your /etc/hosts file"
    echo "3. Install and start the systemd service (see instructions above)"
    echo "4. Run './start_system.sh' to start the development servers"
    echo ""
    echo "📖 Documentation:"
    echo "• Engineer Dashboard: http://localhost:8000/ai-engineer-dashboard.html"
    echo "• Client Dashboard: http://localhost:8000/client-dashboard.html"
    echo "• API Documentation: http://localhost:8000/api"
    echo "• AI Service Health: http://localhost:5000/health"
    echo ""
    echo "🔧 Development:"
    echo "• Run './dev_setup.sh' for development environment"
    echo "• Check logs in ./logs/ directory"
    echo "• Database migrations in laravel_backend/database/migrations/"
    echo ""
    echo "📧 Support: For issues, check the README.md file"
    
    print_success "🚀 Your AI-Powered Inspection System is ready!"
}

# Run main function
main "$@"
