#!/usr/bin/env python
"""
Test NGO dashboard food tracking functionality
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
from donations.models import FoodDonation, Connection
from beneficiaries.models import Beneficiary
from datetime import datetime, timedelta

User = get_user_model()

def test_ngo_dashboard():
    print("Testing NGO Dashboard Food Tracking...")
    
    # Test 1: Create test data
    try:
        # Create NGO user
        ngo_user, created = User.objects.get_or_create(
            username='testngo_dashboard',
            defaults={
                'email': 'ngo@dashboard.com',
                'user_type': 'ngo'
            }
        )
        
        # Create NGO profile
        ngo_profile, created = NGOProfile.objects.get_or_create(
            user=ngo_user,
            defaults={
                'organization_name': 'Test NGO Dashboard',
                'description': 'NGO for dashboard testing',
                'contact_person': 'Test Manager',
                'phone_number': '1234567890',
                'email': 'contact@testngo.com',
                'address': '123 NGO Street',
                'latitude': 28.6139,
                'longitude': 77.2090,
                'is_active': True
            }
        )
        
        # Create donor user
        donor_user, created = User.objects.get_or_create(
            username='testdonor_dashboard',
            defaults={
                'email': 'donor@test.com',
                'user_type': 'general'
            }
        )
        
        # Create food donations
        veg_donation = FoodDonation.objects.create(
            donor=donor_user,
            title='Fresh Vegetables',
            description='Organic vegetables from farm',
            category='vegetarian',
            quantity='10 kg',
            expiration_date=datetime.now() + timedelta(days=2),
            location_name='Farm Market',
            latitude=28.6200,
            longitude=77.2100,
            status='available'
        )
        
        non_veg_donation = FoodDonation.objects.create(
            donor=donor_user,
            title='Cooked Chicken',
            description='Fresh cooked chicken curry',
            category='non_vegetarian',
            quantity='5 kg',
            expiration_date=datetime.now() + timedelta(hours=6),
            location_name='Restaurant Kitchen',
            latitude=28.6100,
            longitude=77.2050,
            status='available'
        )
        
        print("[OK] Test data created successfully")
        print(f"  NGO: {ngo_profile.organization_name}")
        print(f"  Vegetarian donation: {veg_donation.title}")
        print(f"  Non-vegetarian donation: {non_veg_donation.title}")
        
    except Exception as e:
        print(f"[ERROR] Error creating test data: {e}")
        return False
    
    # Test 2: Check dashboard data
    try:
        available_donations = FoodDonation.objects.filter(status='available')
        veg_donations = available_donations.filter(category='vegetarian')
        non_veg_donations = available_donations.filter(category='non_vegetarian')
        
        print(f"[OK] Dashboard data ready")
        print(f"  Total available donations: {available_donations.count()}")
        print(f"  Vegetarian: {veg_donations.count()}")
        print(f"  Non-vegetarian: {non_veg_donations.count()}")
        
    except Exception as e:
        print(f"[ERROR] Error checking dashboard data: {e}")
        return False
    
    print("\n[SUCCESS] NGO Dashboard food tracking is ready!")
    print("\nTo test manually:")
    print("1. Run: python manage.py runserver")
    print("2. Create NGO user account")
    print("3. Go to /ngos/ (NGO Dashboard)")
    print("4. View food tracking map with donations")
    print("5. Test connecting food to beneficiaries")
    
    return True

if __name__ == "__main__":
    test_ngo_dashboard()