#!/usr/bin/env python
"""
Test script to verify NGO map functionality
Run this after setting up the Django environment
"""

import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from ngos.models import NGOProfile

User = get_user_model()

def test_ngo_map_functionality():
    """Test NGO map functionality"""
    print("Testing NGO Map Functionality...")
    
    # Test 1: Check if NGOProfile model works
    try:
        ngo_count = NGOProfile.objects.count()
        print(f"[OK] NGOProfile model accessible. Current NGO count: {ngo_count}")
    except Exception as e:
        print(f"[ERROR] Error accessing NGOProfile model: {e}")
        return False
    
    # Test 2: Check if we can create a test NGO profile
    try:
        # Create a test user if it doesn't exist
        test_user, created = User.objects.get_or_create(
            username='test_ngo_user',
            defaults={
                'email': 'test@ngo.com',
                'user_type': 'ngo'
            }
        )
        
        # Create or update NGO profile
        ngo_profile, created = NGOProfile.objects.get_or_create(
            user=test_user,
            defaults={
                'organization_name': 'Test NGO Organization',
                'description': 'A test NGO for map functionality',
                'contact_person': 'John Doe',
                'phone_number': '+1234567890',
                'email': 'contact@testngo.com',
                'address': '123 Test Street, Test City',
                'latitude': 28.6139,  # New Delhi coordinates
                'longitude': 77.2090,
                'is_active': True
            }
        )
        
        action = "Created" if created else "Found existing"
        print(f"[OK] {action} test NGO profile: {ngo_profile.organization_name}")
        print(f"  Location: {ngo_profile.latitude}, {ngo_profile.longitude}")
        
    except Exception as e:
        print(f"[ERROR] Error creating test NGO profile: {e}")
        return False
    
    # Test 3: Check if we can query active NGOs
    try:
        active_ngos = NGOProfile.objects.filter(is_active=True)
        print(f"[OK] Found {active_ngos.count()} active NGO(s)")
        
        for ngo in active_ngos:
            print(f"  - {ngo.organization_name} at ({ngo.latitude}, {ngo.longitude})")
            
    except Exception as e:
        print(f"[ERROR] Error querying active NGOs: {e}")
        return False
    
    # Test 4: Simulate API data format
    try:
        ngo_data = []
        for ngo in NGOProfile.objects.filter(is_active=True):
            ngo_data.append({
                'id': ngo.id,
                'organization_name': ngo.organization_name,
                'latitude': float(ngo.latitude),
                'longitude': float(ngo.longitude),
                'address': ngo.address,
                'description': ngo.description,
                'contact_person': ngo.contact_person,
                'phone_number': ngo.phone_number,
                'email': ngo.email,
                'is_verified': ngo.is_verified
            })
        
        print(f"[OK] Successfully formatted {len(ngo_data)} NGO(s) for map API")
        
    except Exception as e:
        print(f"[ERROR] Error formatting NGO data for API: {e}")
        return False
    
    print("\n[SUCCESS] All NGO map functionality tests passed!")
    print("\nNext steps:")
    print("1. Run the Django server: python manage.py runserver")
    print("2. Navigate to /ngos/profile/ to test the NGO profile form")
    print("3. Check that markers appear on the map after saving coordinates")
    print("4. Verify the API endpoint at /ngos/api/map-data/")
    
    return True

if __name__ == "__main__":
    test_ngo_map_functionality()