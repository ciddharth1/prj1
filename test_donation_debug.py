#!/usr/bin/env python
"""
Test script to debug donation form submission issues
"""
import os
import django
from decimal import Decimal
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from donations.models import FoodDonation
from donations.forms import FoodDonationForm
from django.utils import timezone

User = get_user_model()

def test_donation_creation():
    """Test creating a donation programmatically"""
    print("=== Testing Donation Creation ===")
    
    # Get or create a test user
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        print("Created test user")
    
    # Prepare timestamps in the format expected by DateTimeInput (datetime-local)
    cooked_dt = (timezone.now() - timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M')
    expiry_dt = (timezone.now() + timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M')

    # Test data (all values as strings as forms expect POSTed strings)
    test_data = {
        'title': 'Test Food Donation',
        'description': 'This is a test donation',
        'category': 'vegetarian',
        'food_type': 'rice',  # must be a valid choice from FOOD_TYPE_CHOICES
        'food_subtype': 'plain',
        'quantity': '5 servings',
        'weight_kg': '2.5',
        'cooking_time': cooked_dt,
        'expiration_date': expiry_dt,
        'storage_temperature': 'refrigerated',
        'packaging_condition': 'sealed',
        'location_name': 'Test Kitchen',
        'latitude': '28.6139',
        'longitude': '77.2090',
    }
    
    print(f"Test data: {test_data}")
    
    # Test form validation
    form = FoodDonationForm(data=test_data)
    print(f"Form is valid: {form.is_valid()}")
    
    if not form.is_valid():
        print(f"Form errors: {form.errors}")
        return False
    
    # Test model creation
    try:
        donation = form.save(commit=False)
        donation.donor = user
        donation.save()
        print(f"Donation created successfully: ID {donation.id}")
        
        # Test AI prediction (no-op but should not fail)
        try:
            ai_result = donation.update_ai_prediction()
            print(f"AI prediction updated: {ai_result}")
        except Exception as e:
            print(f"AI prediction failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"Donation creation failed: {e}")
        return False

def test_form_fields():
    """Test form field validation"""
    print("\n=== Testing Form Field Validation ===")
    
    # Prepare timestamps
    cooked_dt = timezone.now().strftime('%Y-%m-%dT%H:%M')
    expiry_dt = (timezone.now() + timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M')

    # Test missing weight_kg
    invalid_data = {
        'title': 'Test',
        'description': 'Test',
        'category': 'vegetarian',
        'food_type': 'rice',
        'quantity': '1 kg',
        # weight_kg missing
        'cooking_time': cooked_dt,
        'expiration_date': expiry_dt,
        'location_name': 'Test',
        'latitude': '28.6139',
        'longitude': '77.2090',
    }
    
    form = FoodDonationForm(data=invalid_data)
    print(f"Form with missing weight_kg valid: {form.is_valid()}")
    if not form.is_valid():
        print(f"Expected errors: {form.errors}")

def check_database_state():
    """Check current database state"""
    print("\n=== Database State Check ===")
    
    donation_count = FoodDonation.objects.count()
    print(f"Total donations in database: {donation_count}")
    
    if donation_count > 0:
        latest = FoodDonation.objects.latest('created_at')
        print(f"Latest donation: {latest.title} (ID: {latest.id})")
        print(f"Weight: {latest.weight_kg}")
        print(f"Status: {latest.status}")

if __name__ == '__main__':
    check_database_state()
    test_form_fields()
    success = test_donation_creation()
    
    if success:
        print("\nAll tests passed - donation system working correctly")
    else:
        print("\nTests failed - donation system has issues")
