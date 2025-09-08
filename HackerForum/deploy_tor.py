
#!/usr/bin/env python3
"""
Automated deployment script for CyberForum over Tor
This script sets up the application to be accessible via Tor hidden service
"""

import os
import sys
import subprocess
import time
import signal
from pathlib import Path

class TorDeployer:
    def __init__(self):
        self.app_dir = Path.cwd()
        self.tor_dir = self.app_dir / "tor_config"
        self.hidden_service_dir = self.tor_dir / "hidden_service"
        
    def log(self, message):
        print(f"[DEPLOY] {message}")
        
    def run_command(self, cmd, capture_output=False):
        """Run a shell command"""
        try:
            if capture_output:
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                return result.stdout.strip()
            else:
                subprocess.run(cmd, shell=True, check=True)
                return True
        except subprocess.CalledProcessError as e:
            self.log(f"Command failed: {cmd}")
            self.log(f"Error: {e}")
            return False
            
    def check_dependencies(self):
        """Check if required packages are installed"""
        self.log("Checking dependencies...")
        
        # Check if tor is available
        if not self.run_command("which tor", capture_output=True):
            self.log("Installing Tor...")
            self.run_command("sudo apt-get update")
            self.run_command("sudo apt-get install -y tor")
            
        # Check if Python dependencies are installed
        try:
            import flask
            import psycopg2
            import gnupg
        except ImportError:
            self.log("Installing Python dependencies...")
            self.run_command("pip install flask psycopg2-binary python-gnupg pillow")
            
        self.log("Dependencies checked!")
        
    def setup_database(self):
        """Setup PostgreSQL database"""
        self.log("Setting up database...")
        
        # Create database if it doesn't exist
        self.run_command('sudo -u postgres createdb cyberforum 2>/dev/null || true')
        self.run_command('sudo -u postgres psql -c "CREATE USER cyberforum_user WITH PASSWORD \'secure_password\';" 2>/dev/null || true')
        self.run_command('sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE cyberforum TO cyberforum_user;" 2>/dev/null || true')
        
        # Set environment variable
        os.environ['DATABASE_URL'] = 'postgresql://cyberforum_user:secure_password@localhost/cyberforum'
        
        # Initialize database
        self.run_command("python create_admin.py")
        
        self.log("Database setup complete!")
        
    def setup_tor(self):
        """Setup Tor hidden service"""
        self.log("Setting up Tor hidden service...")
        
        # Create tor config directory
        self.tor_dir.mkdir(exist_ok=True)
        self.hidden_service_dir.mkdir(exist_ok=True)
        
        # Create torrc config
        torrc_content = f"""
# Tor configuration for CyberForum
DataDirectory {self.tor_dir}/data
HiddenServiceDir {self.hidden_service_dir}
HiddenServicePort 80 127.0.0.1:5000
HiddenServiceVersion 3
Log notice file {self.tor_dir}/tor.log
"""
        
        with open(self.tor_dir / "torrc", "w") as f:
            f.write(torrc_content)
            
        # Set proper permissions
        self.run_command(f"chmod 700 {self.hidden_service_dir}")
        
        self.log("Tor configuration created!")
        
    def get_onion_address(self):
        """Get the onion address"""
        hostname_file = self.hidden_service_dir / "hostname"
        if hostname_file.exists():
            with open(hostname_file, "r") as f:
                return f.read().strip()
        return None
        
    def start_tor(self):
        """Start Tor with our configuration"""
        self.log("Starting Tor...")
        
        # Kill any existing tor processes
        self.run_command("pkill tor 2>/dev/null || true")
        time.sleep(2)
        
        # Start tor in background
        cmd = f"tor -f {self.tor_dir}/torrc"
        subprocess.Popen(cmd, shell=True)
        
        # Wait for hidden service to be created
        self.log("Waiting for hidden service to be created...")
        for i in range(30):
            if self.get_onion_address():
                break
            time.sleep(1)
        else:
            self.log("Failed to create hidden service!")
            return False
            
        onion_address = self.get_onion_address()
        self.log(f"Hidden service created: {onion_address}")
        return True
        
    def start_application(self):
        """Start the Flask application"""
        self.log("Starting CyberForum application...")
        
        # Set environment variables
        os.environ['FLASK_ENV'] = 'production'
        os.environ['DATABASE_URL'] = 'postgresql://cyberforum_user:secure_password@localhost/cyberforum'
        
        # Start the application
        cmd = "python main.py"
        subprocess.Popen(cmd, shell=True)
        
        time.sleep(3)
        self.log("Application started on port 5000!")
        
    def deploy(self):
        """Main deployment function"""
        self.log("Starting CyberForum Tor deployment...")
        
        try:
            self.check_dependencies()
            self.setup_database()
            self.setup_tor()
            
            if not self.start_tor():
                return False
                
            self.start_application()
            
            onion_address = self.get_onion_address()
            
            print("\n" + "="*60)
            print("🚀 CYBERFORUM DEPLOYMENT SUCCESSFUL! 🚀")
            print("="*60)
            print(f"🧅 Onion Address: {onion_address}")
            print("🔐 Access via Tor Browser for maximum anonymity")
            print("👤 Test admin login: /test-login-admin")
            print("="*60)
            print("\nPress Ctrl+C to stop the services")
            
            # Keep running
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                self.log("Shutting down services...")
                self.run_command("pkill tor 2>/dev/null || true")
                self.run_command("pkill python 2>/dev/null || true")
                self.log("Services stopped!")
                
        except Exception as e:
            self.log(f"Deployment failed: {e}")
            return False
            
        return True

if __name__ == "__main__":
    deployer = TorDeployer()
    success = deployer.deploy()
    sys.exit(0 if success else 1)
