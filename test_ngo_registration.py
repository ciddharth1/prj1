#!/usr/bin/env python
"""
Test NGO registration flow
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

def test_ngo_registration():
    print("Testing NGO Registration Flow...")
    
    # Test 1: Create NGO user
    try:
        # Clean up any existing test user
        User.objects.filter(username='testngo2').delete()
        
        user = User.objects.create_user(
            username='testngo2',
            email='test2@ngo.com',
            password='testpass123',
            user_type='ngo',
            phone_number='1234567890',
            address='123 NGO Street'
        )
        print("[OK] NGO user created successfully")
        print(f"  Username: {user.username}")
        print(f"  User Type: {user.user_type}")
        print(f"  Is NGO: {user.is_ngo}")
    except Exception as e:
        print(f"[ERROR] Error creating NGO user: {e}")
        return False
    
    # Test 2: Verify NGO profile doesn't exist yet
    try:
        profile_exists = NGOProfile.objects.filter(user=user).exists()
        if not profile_exists:
            print("[OK] NGO profile doesn't exist yet (as expected)")
        else:
            print("[WARNING] NGO profile already exists")
    except Exception as e:
        print(f"[ERROR] Error checking NGO profile: {e}")
        return False
    
    # Test 3: Create NGO profile
    try:
        profile = NGOProfile.objects.create(
            user=user,
            organization_name='Test NGO 2',
            description='Test NGO for registration flow',
            contact_person='Jane Doe',
            phone_number='1234567890',
            email='contact@testngo2.com',
            address='123 NGO Street, Test City',
            latitude=28.6139,
            longitude=77.2090,
            is_active=True
        )
        print("[OK] NGO profile created successfully")
        print(f"  Organization: {profile.organization_name}")
        print(f"  Contact: {profile.contact_person}")
        print(f"  Location: {profile.latitude}, {profile.longitude}")
    except Exception as e:
        print(f"[ERROR] Error creating NGO profile: {e}")
        return False
    
    # Test 4: Verify user can access NGO dashboard
    try:
        if user.is_ngo and hasattr(user, 'ngo_profile'):
            print("[OK] User can access NGO dashboard")
        else:
            print("[ERROR] User cannot access NGO dashboard")
            return False
    except Exception as e:
        print(f"[ERROR] Error checking NGO access: {e}")
        return False
    
    print("\n[SUCCESS] NGO registration flow works correctly!")
    print("\nTo test manually:")
    print("1. Run: python manage.py runserver")
    print("2. Go to /accounts/register/")
    print("3. Select 'NGO' as account type")
    print("4. Fill form and register")
    print("5. Should redirect to NGO profile setup")
    print("6. Complete profile and verify redirect to dashboard")
    
    return True

if __name__ == "__main__":
    test_ngo_registration()