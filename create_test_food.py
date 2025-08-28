#!/usr/bin/env python
"""
Create test food donations with different statuses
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

def create_test_food():
    print("Creating test food donations with different statuses...")
    
    # Get or create donor user
    try:
        donor, created = User.objects.get_or_create(
            username='testdonor',
            defaults={
                'email': 'donor@test.com',
                'user_type': 'general'
            }
        )
        print(f"[OK] Donor user ready: {donor.username}")
    except Exception as e:
        print(f"[ERROR] {e}")
        return False
    
    # Create available food (green markers)
    try:
        available_food = [
            {
                'title': 'Fresh Vegetables',
                'description': 'Organic vegetables from farm',
                'category': 'vegetarian',
                'quantity': '10 kg',
                'location_name': 'Farm Market',
                'latitude': 28.6200,
                'longitude': 77.2100,
                'status': 'available'
            },
            {
                'title': 'Cooked Rice',
                'description': 'Fresh cooked rice',
                'category': 'vegetarian',
                'quantity': '5 kg',
                'location_name': 'Community Kitchen',
                'latitude': 28.6150,
                'longitude': 77.2080,
                'status': 'available'
            }
        ]
        
        for food_data in available_food:
            food, created = FoodDonation.objects.get_or_create(
                title=food_data['title'],
                donor=donor,
                defaults={
                    'description': food_data['description'],
                    'category': food_data['category'],
                    'quantity': food_data['quantity'],
                    'expiration_date': datetime.now() + timedelta(days=2),
                    'location_name': food_data['location_name'],
                    'latitude': food_data['latitude'],
                    'longitude': food_data['longitude'],
                    'status': food_data['status']
                }
            )
            if created:
                print(f"[OK] Created available food: {food.title}")
            else:
                print(f"[OK] Available food exists: {food.title}")
                
    except Exception as e:
        print(f"[ERROR] Error creating available food: {e}")
        return False
    
    # Create unavailable food (red markers)
    try:
        unavailable_food = [
            {
                'title': 'Delivered Chicken',
                'description': 'Chicken curry - already delivered',
                'category': 'non_vegetarian',
                'quantity': '3 kg',
                'location_name': 'Restaurant A',
                'latitude': 28.6100,
                'longitude': 77.2050,
                'status': 'delivered'
            },
            {
                'title': 'Connected Bread',
                'description': 'Fresh bread - connected to beneficiary',
                'category': 'vegetarian',
                'quantity': '20 pieces',
                'location_name': 'Bakery Shop',
                'latitude': 28.6180,
                'longitude': 77.2120,
                'status': 'connected'
            }
        ]
        
        for food_data in unavailable_food:
            food, created = FoodDonation.objects.get_or_create(
                title=food_data['title'],
                donor=donor,
                defaults={
                    'description': food_data['description'],
                    'category': food_data['category'],
                    'quantity': food_data['quantity'],
                    'expiration_date': datetime.now() + timedelta(hours=6),
                    'location_name': food_data['location_name'],
                    'latitude': food_data['latitude'],
                    'longitude': food_data['longitude'],
                    'status': food_data['status']
                }
            )
            if created:
                print(f"[OK] Created unavailable food: {food.title} ({food.status})")
            else:
                print(f"[OK] Unavailable food exists: {food.title} ({food.status})")
                
    except Exception as e:
        print(f"[ERROR] Error creating unavailable food: {e}")
        return False
    
    print("\n[SUCCESS] Test food donations created!")
    print("\nMap Legend:")
    print("🟢 Green markers = Available food")
    print("🔴 Red markers = Unavailable food (connected/delivered/expired)")
    print("\nTo test:")
    print("1. Login as NGO (testngo / ngo123)")
    print("2. Go to NGO Dashboard")
    print("3. View the food tracking map")
    
    return True

if __name__ == "__main__":
    create_test_food()