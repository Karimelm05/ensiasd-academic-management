"""
Script to create the first admin user with email notification
Usage: python -m scripts.create_admin
"""
import os
import sys
sys.path.insert(0, os.path.abspath('.'))

from app import create_app, db
from app.models import User, Admin
from werkzeug.security import generate_password_hash
from app.utils.email_service import send_credentials_email
import secrets
import string

def generate_temporary_password(length=12):
    """Generate a secure temporary password"""
    characters = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(characters) for _ in range(length))

def create_first_admin():
    """Create the first admin user"""
    app = create_app()
    
    with app.app_context():
        # Check if admin already exists
        existing_admin = User.query.filter_by(type='admin').first()
        if existing_admin:
            print(f"❌ Admin user already exists: {existing_admin.email}")
            return False
        
        # Get admin details from user input
        print("=" * 60)
        print("CREATE FIRST ADMIN USER")
        print("=" * 60)
        
        name = input("Enter admin name (e.g., 'Admin User'): ").strip()
        if not name:
            print("❌ Name is required")
            return False
        
        email = input("Enter admin email: ").strip()
        if not email:
            print("❌ Email is required")
            return False
        
        # Check if email exists
        if User.query.filter_by(email=email).first():
            print(f"❌ Email {email} already exists")
            return False
        
        department = input("Enter department (optional, press Enter to skip): ").strip() or None
        
        send_email = input("Send credentials via email? (y/n, default: y): ").strip().lower()
        should_send_email = send_email != 'n'
        
        # Generate temporary password
        temp_password = generate_temporary_password()
        hashed_password = generate_password_hash(temp_password)
        
        try:
            # Create User record
            user = User(
                name=name,
                email=email,
                password=hashed_password,
                type='admin'
            )
            db.session.add(user)
            db.session.flush()
            
            # Create Admin record
            admin = Admin(
                user_id=user.id,
                department=department,
                permissions='all'  # First admin gets all permissions
            )
            db.session.add(admin)
            db.session.commit()
            
            print("\n✅ Admin user created successfully!")
            print(f"   Name: {name}")
            print(f"   Email: {email}")
            print(f"   Temporary Password: {temp_password}")
            
            # Send email if requested
            if should_send_email:
                print("\n📧 Sending credentials via email...")
                email_sent = send_credentials_email(
                    email=email,
                    name=name,
                    password=temp_password,
                    role="admin"
                )
                
                if email_sent:
                    print("✅ Credentials email sent successfully!")
                else:
                    print("⚠️  Failed to send email. Please ensure email configuration is correct in .env file")
                    print(f"   Temporary password: {temp_password}")
            else:
                print("\n⚠️  Email not sent. Please save the temporary password:")
                print(f"   {temp_password}")
            
            print("\n" + "=" * 60)
            print("IMPORTANT: Please log in and change your password immediately!")
            print("=" * 60)
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Error creating admin: {str(e)}")
            return False

if __name__ == '__main__':
    create_first_admin()
