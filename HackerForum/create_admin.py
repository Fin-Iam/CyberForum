
from app import app, db
from models import User

def create_sample_admin():
    """Create a sample admin account for testing"""
    with app.app_context():
        # Check if admin already exists
        existing_admin = User.query.filter_by(username='admin').first()
        if existing_admin:
            print("Admin account already exists!")
            print(f"Username: {existing_admin.username}")
            print(f"PGP Fingerprint: {existing_admin.pgp_fingerprint}")
            return existing_admin
        
        # Sample PGP public key (for demonstration - replace with real key in production)
        sample_public_key = """-----BEGIN PGP PUBLIC KEY BLOCK-----
Version: GnuPG v1

mI0EZABCDwEEAL3J5Q2M8F7X9K1N2P4R5S6T7U8V9W0X1Y2Z3A4B5C6D7E8F9G0H
1I2J3K4L5M6N7O8P9Q0R1S2T3U4V5W6X7Y8Z9A0B1C2D3E4F5G6H7I8J9K0L1M2N
3O4P5Q6R7S8T9U0V1W2X3Y4Z5A6B7C8D9E0F1G2H3I4J5K6L7M8N9O0P1Q2R3S4T
5U6V7W8X9Y0Z1A2B3C4D5E6F7G8H9I0J1K2L3M4N5O6P7Q8R9S0T1U2V3W4X5Y6Z
ABEAAAG0IVNhbXBsZSBBZG1pbiA8YWRtaW5AZXhhbXBsZS5jb20+iL4EEwECACgF
AlQAQg8CGyMFCQlmAYAGCwkIBwMCBhUIAgkKCwQWAgMBAh4BAheAAAoJEKhF2C1g
yR8fJ1QD/0O+7M8+N1P2Q3R4S5T6U7V8W9X0Y1Z2A3B4C5D6E7F8G9H0I1J2K3L4
M5N6O7P8Q9R0S1T2U3V4W5X6Y7Z8A9B0C1D2E3F4G5H6I7J8K9L0M1N2O3P4Q5R6
S7T8U9V0W1X2Y3Z4A5B6C7D8E9F0G1H2I3J4K5L6M7N8O9P0Q1R2S3T4U5V6W7X8
Y9Z0A1B2C3D4E5F6G7H8I9J0K1L2M3N4O5P6Q7R8S9T0U1V2W3X4Y5Z6A7B8C9D0
E1F2G3H4I5J6K7L8M9N0O1P2Q3R4S5T6U7V8W9X0Y1Z2A3B4C5D6E7F8G9H0I1J2
=ABCD
-----END PGP PUBLIC KEY BLOCK-----"""
        
        # Create admin user
        admin_user = User(
            pgp_fingerprint='SAMPLE123456789ABCDEFGHIJ012345678901',
            pgp_public_key=sample_public_key,
            username='admin',
            role='admin'
        )
        
        db.session.add(admin_user)
        db.session.commit()
        
        print("Sample admin account created successfully!")
        print(f"Username: {admin_user.username}")
        print(f"Role: {admin_user.role}")
        print(f"PGP Fingerprint: {admin_user.pgp_fingerprint}")
        print("\nNOTE: This is a sample account for testing. In production:")
        print("1. Use a real PGP key pair")
        print("2. Keep the private key secure")
        print("3. Replace this account with proper admin credentials")
        
        return admin_user

if __name__ == '__main__':
    create_sample_admin()
