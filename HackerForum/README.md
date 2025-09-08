# CyberForum

**Secure, PGP-authenticated threaded forum with real-time chat functionality**

CyberForum is a privacy-focused discussion platform that combines traditional threaded forum discussions with real-time chat capabilities. It uses PGP (Pretty Good Privacy) cryptographic authentication instead of traditional usernames and passwords, making it ideal for security-conscious communities and Tor network usage.

## Features

### 🔐 **Security-First Design**
- **PGP Key Authentication**: No passwords required - authenticate using your PGP private key
- **CAPTCHA Protection**: Prevents automated spam and bot attacks
- **Tor Network Compatible**: Designed to work seamlessly over Tor for maximum anonymity
- **No JavaScript Required**: Works without client-side JavaScript for enhanced privacy

### 💬 **Communication Features**
- **Threaded Discussions**: Organize conversations in nested reply threads
- **Real-time Chat**: Live chat functionality within discussion rooms
- **Post Categories**: Organized discussion rooms for different topics
- **Post Pinning**: Moderators and admins can pin important posts

### 👥 **User Roles & Moderation**
- **User Roles**: Admin, Moderator, and User roles with different privileges
- **Content Moderation**: Pin/unpin posts, manage discussions
- **Room Management**: Create and organize discussion categories

### 🎨 **Hacker-Themed Interface**
- **Cyberpunk Aesthetic**: Dark theme with terminal-style interface
- **Matrix Effects**: Subtle background animations and neon glow effects
- **Mobile Responsive**: Works on all devices with Bootstrap 5

## Quick Installation

### Automated Installation (Recommended)

1. **Download the installation script:**
```bash
wget https://raw.githubusercontent.com/yourusername/cyberforum/main/install.sh
# OR
curl -O https://raw.githubusercontent.com/yourusername/cyberforum/main/install.sh
```

2. **Make the script executable and run it:**
```bash
chmod +x install.sh
./install.sh
```

3. **Follow the interactive prompts to:**
   - Choose your web server (Nginx or Lighttpd)
   - Configure domain settings
   - Set up database credentials

4. **Access your forum at:**
   - `http://your-domain.com` (if you configured a domain)
   - `http://localhost` (for local installations)

### Manual Installation

If you prefer to install manually or want to customize the setup:

#### Prerequisites

- **Operating System**: Linux (Ubuntu/Debian, CentOS/RHEL, Arch Linux)
- **Python**: Version 3.8 or higher
- **PostgreSQL**: Version 10 or higher
- **Web Server**: Nginx or Lighttpd (optional but recommended)
- **GnuPG**: For PGP key operations

#### Step 1: Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install python3 python3-pip python3-venv postgresql postgresql-contrib gnupg2 nginx git curl
```

**CentOS/RHEL:**
```bash
sudo yum update -y
sudo yum install python3 python3-pip postgresql postgresql-server postgresql-contrib gnupg2 nginx git curl
```

**Arch Linux:**
```bash
sudo pacman -Sy python python-pip postgresql gnupg nginx git curl
```

#### Step 2: Setup PostgreSQL

1. **Start PostgreSQL service:**
```bash
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

2. **Create database and user:**
```bash
sudo -u postgres createdb cyberforum
sudo -u postgres createuser cyberforum_user
sudo -u postgres psql -c "ALTER USER cyberforum_user WITH PASSWORD 'your_secure_password';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE cyberforum TO cyberforum_user;"
```

#### Step 3: Setup CyberForum Application

1. **Clone or download the source code:**
```bash
git clone https://github.com/yourusername/cyberforum.git
cd cyberforum
```

2. **Create virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate
```

3. **Install Python dependencies:**
```bash
pip install --upgrade pip
pip install flask flask-sqlalchemy psycopg2-binary python-gnupg pillow gunicorn
```

4. **Create environment file:**
```bash
cat > .env << EOF
DATABASE_URL=postgresql://cyberforum_user:your_secure_password@localhost/cyberforum
SESSION_SECRET=$(openssl rand -base64 32)
EOF
```

5. **Initialize the database:**
```bash
python3 -c "from app import init_db; init_db()"
```

#### Step 4: Configure Web Server

**Nginx Configuration:**

Create `/etc/nginx/sites-available/cyberforum`:
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static {
        alias /path/to/cyberforum/static;
        expires 1y;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/cyberforum /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

**Lighttpd Configuration:**

Create `/etc/lighttpd/conf-available/cyberforum.conf`:
```
server.modules += ( "mod_proxy" )

proxy.server = ( "" => (
    ( "host" => "127.0.0.1", "port" => 5000 )
))

alias.url = ( "/static/" => "/path/to/cyberforum/static/" )
```

Enable and restart:
```bash
sudo lighttpd-enable-mod cyberforum
sudo systemctl restart lighttpd
```

#### Step 5: Create Systemd Service

Create `/etc/systemd/system/cyberforum.service`:
```ini
[Unit]
Description=CyberForum - Secure Threaded Forum
After=network.target postgresql.service

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/cyberforum
Environment=PATH=/path/to/cyberforum/venv/bin
EnvironmentFile=/path/to/cyberforum/.env
ExecStart=/path/to/cyberforum/venv/bin/gunicorn --bind 127.0.0.1:5000 --workers 4 main:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl start cyberforum
sudo systemctl enable cyberforum
```

## PGP Authentication Setup

### For Users

1. **Generate a PGP key pair (if you don't have one):**
```bash
gpg --full-generate-key
```

2. **Export your public key:**
```bash
gpg --armor --export your@email.com > my_public_key.asc
```

3. **Sign a message for authentication:**
```bash
echo "Login to CyberForum $(date)" > message.txt
gpg --armor --detach-sign message.txt
```

4. **Login to CyberForum:**
   - Paste your public key
   - Paste the original message
   - Paste the signature
   - Complete the CAPTCHA

### Test Admin Account

A test administrator account is created during installation:
- **Username**: TestAdmin  
- **PGP Fingerprint**: TESTADMIN123456789ABCDEF
- **Role**: Administrator

**⚠️ WARNING**: Change or remove this test account in production environments!

## Configuration

### Environment Variables

Create a `.env` file in your application directory:

```bash
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost/database_name

# Session Security
SESSION_SECRET=your-random-secret-key

# Optional: Custom Settings
DEBUG=False
FLASK_ENV=production
```

### Security Considerations

1. **Change Default Secrets**: Always generate new session secrets
2. **Remove Test Accounts**: Delete or modify test admin accounts
3. **Enable HTTPS**: Use SSL certificates in production
4. **Firewall Configuration**: Restrict access to necessary ports only
5. **Regular Updates**: Keep all dependencies updated

## Usage

### Creating Your First Post

1. Navigate to your CyberForum installation
2. Click "PGP Login" 
3. Authenticate with your PGP key
4. Choose a discussion room
5. Click "Create New Post"
6. Fill out the form and complete the CAPTCHA

### Moderator Functions

Moderators and administrators can:
- Pin important posts to the top of rooms
- Create new discussion rooms
- Manage content within their assigned areas

### Chat Functionality

Each room includes a real-time chat sidebar where users can:
- Send instant messages
- View chat history
- Participate in live discussions

## Troubleshooting

### Common Issues

**Database Connection Errors:**
- Check PostgreSQL service is running: `sudo systemctl status postgresql`
- Verify database credentials in `.env` file
- Ensure database exists and user has proper permissions

**PGP Authentication Failures:**
- Verify GnuPG is properly installed: `gpg --version`
- Check that your public key is valid: `gpg --list-keys`
- Ensure signature matches the message exactly

**Service Won't Start:**
- Check service logs: `sudo journalctl -u cyberforum -f`
- Verify Python dependencies are installed in virtual environment
- Check file permissions and ownership

**Web Server Issues:**
- Test Nginx configuration: `sudo nginx -t`
- Check if port 5000 is accessible: `curl http://localhost:5000`
- Verify proxy settings in web server config

### Logs and Debugging

- **Application logs**: `sudo journalctl -u cyberforum -f`
- **Nginx logs**: `/var/log/nginx/error.log`
- **PostgreSQL logs**: `/var/log/postgresql/`
- **Enable debug mode**: Set `DEBUG=True` in `.env` (development only)

## Development

### Local Development Setup

1. **Clone repository:**
```bash
git clone https://github.com/yourusername/cyberforum.git
cd cyberforum
```

2. **Setup virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Setup development database:**
```bash
createdb cyberforum_dev
export DATABASE_URL="postgresql://localhost/cyberforum_dev"
python3 -c "from app import init_db; init_db()"
```

4. **Run development server:**
```bash
python3 main.py
```

### Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and test thoroughly
4. Submit a pull request with detailed description

## License

This project is released under the MIT License. See the LICENSE file for details.

## Security Notice

This software is provided as-is for educational and research purposes. While designed with security in mind, please:

- Conduct your own security audit before production use
- Keep all dependencies updated
- Follow security best practices for your environment
- Report security vulnerabilities responsibly

## Support

For support and questions:

- **Issues**: Report bugs and feature requests on GitHub
- **Security**: Email security issues privately to maintainers
- **Community**: Join discussions in our forum

---

**CyberForum** - Secure, Anonymous, Decentralized Communication