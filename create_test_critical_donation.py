#!/usr/bin/env python
"""
Create a test donation with critical urgency to test the timer system
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from donations.models import FoodDonation
from datetime import datetime, timedelta
from django.utils import timezone

User = get_user_model()

def create_critical_donation():
    """Create a donation that expires in 3 hours for testing"""
    print("Creating critical test donation...")
    
    admin_user = User.objects.filter(username='admin').first()
    if not admin_user:
        print("Admin user not found")
        return
    
    # Create donation that expires in 3 hours
    expiry_time = timezone.now() + timedelta(hours=3)
    cooking_time = timezone.now() - timedelta(hours=1)
    
    donation = FoodDonation.objects.create(
        donor=admin_user,
        title="URGENT - Fresh Sandwiches (Test)",
        description="Test donation for urgent timer display",
        category='vegetarian',
        food_type='prepared_food',
        food_subtype='sandwich',
        quantity='10 pieces',
        weight_kg=2.0,
        cooking_time=cooking_time,
        expiration_date=expiry_time,
        storage_temperature='room_temperature',  # This will make it expire faster
        packaging_condition='open',  # This will also reduce shelf life
        location_name='Test Kitchen',
        latitude=28.6139,
        longitude=77.2090,
        status='available'
    )
    
    # Update AI prediction
    prediction = donation.update_ai_prediction()
    
    print(f"Created donation: {donation.title}")
    print(f"AI predicted spoilage: {donation.ai_predicted_spoilage}")
    print(f"Urgency level: {donation.spoilage_urgency_level}")
    print(f"Hours remaining: {prediction['hours_remaining']:.1f}")
    
    return donation

def create_expired_donation():
    """Create a donation that has already expired"""
    print("\nCreating expired test donation...")
    
    admin_user = User.objects.filter(username='admin').first()
    if not admin_user:
        print("Admin user not found")
        return
    
    # Create donation that expired 1 hour ago
    expiry_time = timezone.now() - timedelta(hours=1)
    cooking_time = timezone.now() - timedelta(hours=3)
    
    donation = FoodDonation.objects.create(
        donor=admin_user,
        title="EXPIRED - Old Bread (Test)",
        description="Test donation for expired display",
        category='vegetarian',
        food_type='grains',
        food_subtype='bread',
        quantity='5 loaves',
        weight_kg=1.5,
        cooking_time=cooking_time,
        expiration_date=expiry_time,
        storage_temperature='room_temperature',
        packaging_condition='open',
        location_name='Test Bakery',
        latitude=28.6139,
        longitude=77.2090,
        status='available'
    )
    
    # Update AI prediction
    prediction = donation.update_ai_prediction()
    
    print(f"Created donation: {donation.title}")
    print(f"AI predicted spoilage: {donation.ai_predicted_spoilage}")
    print(f"Urgency level: {donation.spoilage_urgency_level}")
    print(f"Hours remaining: {prediction['hours_remaining']:.1f}")
    
    return donation

if __name__ == '__main__':
    create_critical_donation()
    create_expired_donation()
    print("\nTest donations created! Check the dashboard to see timer functionality.")
