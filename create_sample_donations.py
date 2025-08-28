#!/usr/bin/env python
"""
Create sample food donations
"""

import os
import sys
import django
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from donations.models import FoodDonation
from django.utils import timezone

User = get_user_model()

def create_sample_donations():
    print("Creating sample food donations...")
    
    # Create donor user
    donor, created = User.objects.get_or_create(
        username='sample_donor',
        defaults={'email': 'donor@example.com', 'user_type': 'donor'}
    )
    
    # Sample donations
    donations = [
        {
            'title': 'Fresh Vegetables from Restaurant',
            'description': 'Mixed vegetables including tomatoes, onions, and leafy greens. Perfect for cooking meals.',
            'category': 'vegetarian',
            'quantity': '15 kg',
            'location_name': 'Downtown Restaurant, Main Street',
            'latitude': 28.6139,
            'longitude': 77.2090,
        },
        {
            'title': 'Cooked Rice and Dal',
            'description': 'Freshly prepared rice and lentil curry. Ready to eat, serves 20 people.',
            'category': 'vegetarian', 
            'quantity': '20 servings',
            'location_name': 'Community Kitchen, Central Plaza',
            'latitude': 28.6200,
            'longitude': 77.2100,
        },
        {
            'title': 'Chicken Curry and Bread',
            'description': 'Homemade chicken curry with fresh bread. Serves 15 people.',
            'category': 'non_vegetarian',
            'quantity': '15 servings',
            'location_name': 'Family Restaurant, Food Court',
            'latitude': 28.6080,
            'longitude': 77.2050,
        }
    ]
    
    for donation_data in donations:
        donation, created = FoodDonation.objects.get_or_create(
            title=donation_data['title'],
            defaults={
                'donor': donor,
                'description': donation_data['description'],
                'category': donation_data['category'],
                'quantity': donation_data['quantity'],
                'expiration_date': timezone.now() + timedelta(hours=6),
                'location_name': donation_data['location_name'],
                'latitude': donation_data['latitude'],
                'longitude': donation_data['longitude'],
                'status': 'available'
            }
        )
        if created:
            print(f"[OK] Created: {donation.title}")
        else:
            print(f"[EXISTS] {donation.title}")
    
    print("Sample donations created successfully!")

if __name__ == "__main__":
    create_sample_donations()