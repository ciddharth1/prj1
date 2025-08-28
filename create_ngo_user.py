#!/usr/bin/env python
"""
Create NGO test user with credentials
"""

import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from ngos.models import NGOProfile

User = get_user_model()

def create_ngo_user():
    print("Creating NGO test user...")
    
    # Create NGO user
    try:
        user = User.objects.create_user(
            username='testngo',
            email='ngo@test.com',
            password='ngo123',
            user_type='ngo'
        )
        print("[OK] NGO user created successfully")
        print(f"Username: testngo")
        print(f"Password: ngo123")
        print(f"Email: ngo@test.com")
    except Exception as e:
        if "UNIQUE constraint failed" in str(e):
            user = User.objects.get(username='testngo')
            user.set_password('ngo123')
            user.save()
            print("[OK] NGO user already exists, password updated")
            print(f"Username: testngo")
            print(f"Password: ngo123")
        else:
            print(f"[ERROR] {e}")
            return False
    
    # Create NGO profile
    try:
        profile, created = NGOProfile.objects.get_or_create(
            user=user,
            defaults={
                'organization_name': 'Test NGO',
                'description': 'Test NGO for dashboard',
                'contact_person': 'NGO Manager',
                'phone_number': '1234567890',
                'email': 'contact@testngo.com',
                'address': '123 NGO Street, Delhi',
                'latitude': 28.6139,
                'longitude': 77.2090,
                'is_active': True
            }
        )
        
        if created:
            print("[OK] NGO profile created")
        else:
            print("[OK] NGO profile already exists")
            
        print(f"Organization: {profile.organization_name}")
        print(f"Location: {profile.address}")
        
    except Exception as e:
        print(f"[ERROR] Error creating profile: {e}")
        return False
    
    print("\n=== NGO LOGIN CREDENTIALS ===")
    print("Username: testngo")
    print("Password: ngo123")
    print("Type: NGO")
    print("\nTo login:")
    print("1. Go to /accounts/login/")
    print("2. Use above credentials")
    print("3. Access NGO Dashboard at /ngos/")
    
    return True

if __name__ == "__main__":
    create_ngo_user()