#!/usr/bin/env python
"""
Test food donation map functionality
"""

import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from donations.models import FoodDonation
from datetime import datetime, timedelta

User = get_user_model()

def test_donation_map():
    print("Testing Food Donation Map Functionality...")
    
    # Test 1: Create test user
    try:
        user, created = User.objects.get_or_create(
            username='testdonor',
            defaults={
                'email': 'donor@test.com',
                'user_type': 'general'
            }
        )
        print("[OK] Test donor user ready")
    except Exception as e:
        print(f"[ERROR] Error creating user: {e}")
        return False
    
    # Test 2: Create food donation with coordinates
    try:
        donation = FoodDonation.objects.create(
            donor=user,
            title='Test Food Donation',
            description='Test food for map functionality',
            category='vegetarian',
            quantity='5 kg',
            expiration_date=datetime.now() + timedelta(days=2),
            location_name='Test Location',
            latitude=28.6139,
            longitude=77.2090
        )
        print("[OK] Food donation created successfully")
        print(f"  Title: {donation.title}")
        print(f"  Location: {donation.location_name}")
        print(f"  Coordinates: {donation.latitude}, {donation.longitude}")
    except Exception as e:
        print(f"[ERROR] Error creating donation: {e}")
        return False
    
    # Test 3: Query donations for map display
    try:
        donations = FoodDonation.objects.filter(status='available')
        print(f"[OK] Found {donations.count()} available donation(s)")
        
        for donation in donations:
            print(f"  - {donation.title} at ({donation.latitude}, {donation.longitude})")
    except Exception as e:
        print(f"[ERROR] Error querying donations: {e}")
        return False
    
    print("\n[SUCCESS] Food donation map functionality works!")
    print("\nTo test manually:")
    print("1. Run: python manage.py runserver")
    print("2. Go to /donations/add/")
    print("3. Fill form and use map to set location")
    print("4. Verify coordinates are set correctly")
    
    return True

if __name__ == "__main__":
    test_donation_map()