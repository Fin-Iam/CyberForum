#!/bin/bash

# CyberForum Installation Script
# Secure, PGP-authenticated threaded forum with chat functionality

set -e

echo "=========================================="
echo "   CyberForum Installation Script"
echo "=========================================="
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# Check if running as root
check_root() {
    if [[ $EUID -eq 0 ]]; then
        print_error "This script should not be run as root for security reasons."
        print_status "Please run as a regular user with sudo privileges."
        exit 1
    fi
}

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if command -v apt-get &> /dev/null; then
            OS="debian"
            PKG_MANAGER="apt-get"
        elif command -v yum &> /dev/null; then
            OS="rhel"
            PKG_MANAGER="yum"
        elif command -v pacman &> /dev/null; then
            OS="arch"
            PKG_MANAGER="pacman"
        else
            print_error "Unsupported Linux distribution"
            exit 1
        fi
    else
        print_error "Unsupported operating system: $OSTYPE"
        print_status "This script supports Debian/Ubuntu, RHEL/CentOS, and Arch Linux"
        exit 1
    fi
    
    print_status "Detected OS: $OS"
}

# Install system dependencies
install_dependencies() {
    print_header "Installing system dependencies..."
    
    case $OS in
        "debian")
            sudo apt-get update
            sudo apt-get install -y python3 python3-pip python3-venv postgresql postgresql-contrib gnupg2 git curl
            ;;
        "rhel")
            sudo yum update -y
            sudo yum install -y python3 python3-pip postgresql postgresql-server postgresql-contrib gnupg2 git curl
            ;;
        "arch")
            sudo pacman -Sy --noconfirm python python-pip postgresql gnupg git curl
            ;;
    esac
    
    print_status "System dependencies installed successfully"
}

# Choose web server
choose_webserver() {
    print_header "Choose your web server:"
    echo "1) Nginx (Recommended)"
    echo "2) Lighttpd"
    echo "3) Skip web server setup (manual configuration)"
    echo ""
    
    while true; do
        read -p "Enter your choice (1-3): " choice
        case $choice in
            1)
                WEBSERVER="nginx"
                break
                ;;
            2)
                WEBSERVER="lighttpd"
                break
                ;;
            3)
                WEBSERVER="none"
                break
                ;;
            *)
                print_error "Invalid choice. Please enter 1, 2, or 3."
                ;;
        esac
    done
    
    print_status "Selected web server: $WEBSERVER"
}

# Install web server
install_webserver() {
    if [[ "$WEBSERVER" == "none" ]]; then
        print_warning "Skipping web server installation"
        return
    fi
    
    print_header "Installing $WEBSERVER..."
    
    case $OS in
        "debian")
            sudo apt-get install -y $WEBSERVER
            ;;
        "rhel")
            sudo yum install -y $WEBSERVER
            ;;
        "arch")
            sudo pacman -S --noconfirm $WEBSERVER
            ;;
    esac
    
    print_status "$WEBSERVER installed successfully"
}

# Setup PostgreSQL
setup_postgresql() {
    print_header "Setting up PostgreSQL..."
    
    # Start PostgreSQL service
    case $OS in
        "debian")
            sudo systemctl start postgresql
            sudo systemctl enable postgresql
            ;;
        "rhel")
            if [[ ! -f /var/lib/pgsql/data/postgresql.conf ]]; then
                sudo postgresql-setup initdb
            fi
            sudo systemctl start postgresql
            sudo systemctl enable postgresql
            ;;
        "arch")
            sudo systemctl start postgresql
            sudo systemctl enable postgresql
            if [[ ! -d /var/lib/postgres/data ]]; then
                sudo -u postgres initdb -D /var/lib/postgres/data
            fi
            ;;
    esac
    
    # Create database and user
    print_status "Creating database and user..."
    
    DB_NAME="cyberforum"
    DB_USER="cyberforum_user"
    DB_PASS=$(openssl rand -base64 32)
    
    sudo -u postgres createdb $DB_NAME 2>/dev/null || true
    sudo -u postgres psql -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASS';" 2>/dev/null || true
    sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;" 2>/dev/null || true
    
    # Save database credentials
    echo "DATABASE_URL=postgresql://$DB_USER:$DB_PASS@localhost/$DB_NAME" > .env
    
    print_status "PostgreSQL setup completed"
}

# Download and setup CyberForum
setup_cyberforum() {
    print_header "Setting up CyberForum application..."
    
    # Create application directory
    APP_DIR="/opt/cyberforum"
    sudo mkdir -p $APP_DIR
    sudo chown $USER:$USER $APP_DIR
    
    # Copy files to application directory
    if [[ -f "main.py" ]]; then
        # Running from source directory
        cp -r . $APP_DIR/
    else
        print_error "CyberForum source files not found!"
        print_status "Please run this script from the CyberForum source directory"
        exit 1
    fi
    
    cd $APP_DIR
    
    # Create virtual environment
    python3 -m venv venv
    source venv/bin/activate
    
    # Install Python dependencies
    pip install --upgrade pip
    pip install flask flask-sqlalchemy psycopg2-binary python-gnupg pillow gunicorn
    
    # Setup environment variables
    SESSION_SECRET=$(openssl rand -base64 32)
    echo "SESSION_SECRET=$SESSION_SECRET" >> .env
    
    # Initialize database
    python3 -c "from app import init_db; init_db()"
    
    print_status "CyberForum application setup completed"
}

# Configure Nginx
configure_nginx() {
    if [[ "$WEBSERVER" != "nginx" ]]; then
        return
    fi
    
    print_header "Configuring Nginx..."
    
    # Get domain name
    read -p "Enter your domain name (or press Enter for localhost): " DOMAIN
    if [[ -z "$DOMAIN" ]]; then
        DOMAIN="localhost"
    fi
    
    # Create Nginx configuration
    sudo tee /etc/nginx/sites-available/cyberforum > /dev/null <<EOF
server {
    listen 80;
    server_name $DOMAIN;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";
    
    # Rate limiting
    limit_req_zone \$binary_remote_addr zone=login:10m rate=1r/s;
    limit_req_zone \$binary_remote_addr zone=api:10m rate=10r/s;
    
    location / {
        limit_req zone=api burst=20 nodelay;
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
    
    location /login {
        limit_req zone=login burst=5 nodelay;
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
    
    # Static files
    location /static {
        alias $APP_DIR/static;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
EOF
    
    # Enable site
    sudo ln -sf /etc/nginx/sites-available/cyberforum /etc/nginx/sites-enabled/
    sudo rm -f /etc/nginx/sites-enabled/default
    
    # Test and restart Nginx
    sudo nginx -t
    sudo systemctl restart nginx
    sudo systemctl enable nginx
    
    print_status "Nginx configured successfully"
}

# Configure Lighttpd
configure_lighttpd() {
    if [[ "$WEBSERVER" != "lighttpd" ]]; then
        return
    fi
    
    print_header "Configuring Lighttpd..."
    
    # Get domain name
    read -p "Enter your domain name (or press Enter for localhost): " DOMAIN
    if [[ -z "$DOMAIN" ]]; then
        DOMAIN="localhost"
    fi
    
    # Create Lighttpd configuration
    sudo tee /etc/lighttpd/conf-available/cyberforum.conf > /dev/null <<EOF
server.modules += ( "mod_proxy" )
server.modules += ( "mod_setenv" )

# Security headers
setenv.add-response-header += (
    "X-Frame-Options" => "DENY",
    "X-Content-Type-Options" => "nosniff",
    "X-XSS-Protection" => "1; mode=block",
    "Strict-Transport-Security" => "max-age=31536000; includeSubDomains"
)

# Proxy to Flask application
proxy.server = ( "" => (
    ( "host" => "127.0.0.1", "port" => 5000 )
))

# Static files
alias.url = ( "/static/" => "$APP_DIR/static/" )
EOF
    
    # Enable configuration
    sudo lighttpd-enable-mod cyberforum
    sudo systemctl restart lighttpd
    sudo systemctl enable lighttpd
    
    print_status "Lighttpd configured successfully"
}

# Create systemd service
create_service() {
    print_header "Creating systemd service..."
    
    sudo tee /etc/systemd/system/cyberforum.service > /dev/null <<EOF
[Unit]
Description=CyberForum - Secure Threaded Forum
After=network.target postgresql.service

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR
Environment=PATH=$APP_DIR/venv/bin
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/gunicorn --bind 127.0.0.1:5000 --workers 4 --timeout 120 main:app
Restart=always
RestartSec=10

# Security settings
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$APP_DIR

[Install]
WantedBy=multi-user.target
EOF
    
    sudo systemctl daemon-reload
    sudo systemctl start cyberforum
    sudo systemctl enable cyberforum
    
    print_status "CyberForum service created and started"
}

# Setup firewall
setup_firewall() {
    print_header "Configuring firewall..."
    
    if command -v ufw &> /dev/null; then
        sudo ufw --force enable
        sudo ufw allow ssh
        sudo ufw allow http
        sudo ufw allow https
        print_status "UFW firewall configured"
    elif command -v firewall-cmd &> /dev/null; then
        sudo systemctl start firewalld
        sudo systemctl enable firewalld
        sudo firewall-cmd --permanent --add-service=ssh
        sudo firewall-cmd --permanent --add-service=http
        sudo firewall-cmd --permanent --add-service=https
        sudo firewall-cmd --reload
        print_status "Firewalld configured"
    else
        print_warning "No firewall detected. Please configure iptables manually."
    fi
}

# Main installation function
main() {
    echo "This script will install CyberForum with the following components:"
    echo "- Python 3 and required packages"
    echo "- PostgreSQL database"
    echo "- Web server (Nginx or Lighttpd)"
    echo "- Systemd service"
    echo "- Basic firewall configuration"
    echo ""
    
    read -p "Do you want to continue? (y/N): " confirm
    if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
        print_status "Installation cancelled"
        exit 0
    fi
    
    check_root
    detect_os
    choose_webserver
    
    install_dependencies
    install_webserver
    setup_postgresql
    setup_cyberforum
    configure_nginx
    configure_lighttpd
    create_service
    setup_firewall
    
    # Installation complete
    echo ""
    echo "=========================================="
    echo -e "${GREEN}  CyberForum Installation Complete!${NC}"
    echo "=========================================="
    echo ""
    echo "Application Details:"
    echo "- Installation Directory: $APP_DIR"
    echo "- Service: cyberforum"
    echo "- Database: PostgreSQL ($DB_NAME)"
    echo "- Web Server: $WEBSERVER"
    echo ""
    echo "Access your forum at:"
    if [[ "$DOMAIN" == "localhost" ]]; then
        echo "- http://localhost"
    else
        echo "- http://$DOMAIN"
    fi
    echo ""
    echo "Service Management:"
    echo "- Start:   sudo systemctl start cyberforum"
    echo "- Stop:    sudo systemctl stop cyberforum"
    echo "- Restart: sudo systemctl restart cyberforum"
    echo "- Status:  sudo systemctl status cyberforum"
    echo "- Logs:    sudo journalctl -u cyberforum -f"
    echo ""
    echo "Test Admin Account:"
    echo "- Username: TestAdmin"
    echo "- PGP Fingerprint: TESTADMIN123456789ABCDEF"
    echo "- Role: Administrator"
    echo ""
    print_status "Installation completed successfully!"
    print_warning "Please change the test admin account details in production!"
}

# Run main function
main "$@"