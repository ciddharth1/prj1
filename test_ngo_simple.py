#!/usr/bin/env python
"""
Simple test to verify NGO functionality works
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

def test_ngo_functionality():
    print("Testing NGO functionality...")
    
    # Test 1: Create NGO user
    try:
        user = User.objects.create_user(
            username='testngo',
            email='test@ngo.com',
            password='testpass123',
            user_type='ngo'
        )
        print("[OK] NGO user created successfully")
    except Exception as e:
        print(f"[ERROR] Error creating NGO user: {e}")
        return False
    
    # Test 2: Create NGO profile
    try:
        profile = NGOProfile.objects.create(
            user=user,
            organization_name='Test NGO Organization',
            description='Test NGO for map functionality',
            contact_person='John Doe',
            phone_number='1234567890',
            email='contact@testngo.com',
            address='123 Test Street, Test City',
            latitude=28.6139,
            longitude=77.2090,
            is_active=True
        )
        print("[OK] NGO profile created successfully")
        print(f"  Organization: {profile.organization_name}")
        print(f"  Location: {profile.latitude}, {profile.longitude}")
    except Exception as e:
        print(f"[ERROR] Error creating NGO profile: {e}")
        return False
    
    # Test 3: Test API data format
    try:
        from ngos.views import ngo_map_data
        from django.test import RequestFactory
        from django.contrib.auth.models import AnonymousUser
        
        factory = RequestFactory()
        request = factory.get('/ngos/api/map-data/')
        request.user = user
        
        response = ngo_map_data(request)
        print("[OK] NGO map API endpoint works")
        print(f"  Response status: {response.status_code}")
    except Exception as e:
        print(f"[ERROR] Error testing API: {e}")
        return False
    
    print("\n[SUCCESS] All tests passed!")
    print("\nTo test manually:")
    print("1. Run: python manage.py runserver")
    print("2. Create an NGO user account")
    print("3. Go to /ngos/profile/")
    print("4. Fill form and save - should see success message")
    print("5. Check map shows markers")
    
    return True

if __name__ == "__main__":
    test_ngo_functionality()