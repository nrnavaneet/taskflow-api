#!/usr/bin/env python
"""
Script to create an admin user.
Usage: python scripts/create_admin.py <email> <username> <password>
"""
import sys
from app import create_app, db
from app.models.user import User

def create_admin(email, username, password):
    app = create_app()
    with app.app_context():
        # Check if user already exists
        existing = User.query.filter_by(email=email).first()
        if existing:
            print(f"User with email {email} already exists")
            return False
        
        admin = User(
            email=email,
            username=username,
            is_admin=True,
            email_verified=True
        )
        admin.set_password(password)
        
        db.session.add(admin)
        db.session.commit()
        
        print(f"Admin user created: {email}")
        return True

if __name__ == '__main__':
    if len(sys.argv) != 4:
        print("Usage: python scripts/create_admin.py <email> <username> <password>")
        sys.exit(1)
    
    create_admin(sys.argv[1], sys.argv[2], sys.argv[3])

