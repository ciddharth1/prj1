#!/usr/bin/env python
"""
Test NGO form submission and database saving
"""

import os
import sys
import django

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from ngos.forms import NGOProfileForm
from ngos.models import NGOProfile

User = get_user_model()

def test_ngo_form():
    print("Testing NGO Form Submission...")
    
    # Create test user
    test_user, created = User.objects.get_or_create(
        username='test_ngo_form',
        defaults={'email': 'test@ngoform.com', 'user_type': 'ngo'}
    )
    
    # Test form data
    form_data = {
        'organization_name': 'Test NGO Organization',
        'description': 'A test NGO for form validation',
        'contact_person': 'John Doe',
        'phone_number': '+1234567890',
        'email': 'contact@testngo.com',
        'address': '123 Test Street, Test City',
        'latitude': 28.6139,
        'longitude': 77.2090,
        'website': 'https://testngo.com',
        'is_active': True
    }
    
    # Test form validation
    form = NGOProfileForm(data=form_data)
    if form.is_valid():
        print("[OK] Form validation passed")
        
        # Test saving
        try:
            ngo_profile = form.save(commit=False)
            ngo_profile.user = test_user
            ngo_profile.save()
            print(f"[OK] NGO profile saved: {ngo_profile.organization_name}")
            print(f"  Location: {ngo_profile.latitude}, {ngo_profile.longitude}")
            return True
        except Exception as e:
            print(f"[ERROR] Failed to save NGO profile: {e}")
            return False
    else:
        print(f"[ERROR] Form validation failed: {form.errors}")
        return False

if __name__ == "__main__":
    test_ngo_form()