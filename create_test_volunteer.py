#!/usr/bin/env python
"""
Create test volunteer data
"""

import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from volunteer_management.models import Volunteer

User = get_user_model()

def create_test_volunteer():
    print("Creating test volunteer...")
    
    try:
        # Create volunteer user
        user, created = User.objects.get_or_create(
            username='testvolunteer',
            defaults={
                'email': 'volunteer@test.com',
                'user_type': 'general',
                'first_name': 'Test',
                'last_name': 'Volunteer'
            }
        )
        
        # Create volunteer profile
        volunteer, created = Volunteer.objects.get_or_create(
            user=user,
            defaults={
                'phone_number': '1234567890',
                'address': '123 Volunteer Street, Delhi',
                'latitude': 28.6139,
                'longitude': 77.2090,
                'skills': ['driver', 'deliverer'],
                'availability': ['weekday_morning', 'weekend_afternoon'],
                'max_distance_km': 25.0,
                'is_active': True,
                'rating': 4.5,
                'total_tasks_completed': 5,
                'response_time_avg': 15.0
            }
        )
        
        if created:
            print("[OK] Test volunteer created successfully")
        else:
            print("[OK] Test volunteer already exists")
            
        print(f"Username: {user.username}")
        print(f"Name: {user.get_full_name()}")
        print(f"Skills: {volunteer.skills}")
        print(f"Reliability Score: {volunteer.reliability_score:.2f}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error creating volunteer: {e}")
        return False

if __name__ == "__main__":
    create_test_volunteer()