#!/usr/bin/env python
"""
Test donation form submission to identify weight_kg issue
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from donations.models import FoodDonation

User = get_user_model()

def test_donation_form_submission():
    """Test donation form submission with various scenarios"""
    print("TESTING DONATION FORM SUBMISSION")
    print("=" * 50)
    
    client = Client()
    client.login(username='admin', password='admin123')
    
    # Test 1: Check current form structure
    print("1. Checking form structure...")
    response = client.get('/donations/add/')
    if response.status_code == 200:
        content = response.content.decode()
        has_weight_field = 'weight_kg' in content
        has_quantity_field = 'quantity' in content
        print(f"   Form has weight_kg field: {has_weight_field}")
        print(f"   Form has quantity field: {has_quantity_field}")
    
    # Test 2: Submit form with proper weight_kg
    print("\n2. Testing form submission with weight_kg...")
    form_data = {
        'title': 'Test Weight Donation',
        'description': 'Testing weight field',
        'category': 'vegetarian',
        'quantity': '5 pieces',
        'weight_kg': '2.5',  # Explicit weight value
        'cooking_time': '2025-08-23T12:00',
        'expiration_date': '2025-08-24T12:00',
        'location_name': 'Test Kitchen',
        'latitude': '28.6139',
        'longitude': '77.2090'
    }
    
    try:
        response = client.post('/donations/add/', form_data)
        if response.status_code in [200, 302]:
            print("   [OK] Form submission successful with weight_kg")
            
            # Check if donation was created
            donation = FoodDonation.objects.filter(title='Test Weight Donation').first()
            if donation:
                print(f"   [OK] Donation created with weight_kg: {donation.weight_kg}")
            else:
                print("   [ERROR] Donation not found in database")
        else:
            print(f"   [ERROR] Form submission failed: {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] Exception during submission: {e}")
    
    # Test 3: Submit form without weight_kg
    print("\n3. Testing form submission without weight_kg...")
    form_data_no_weight = form_data.copy()
    del form_data_no_weight['weight_kg']
    
    try:
        response = client.post('/donations/add/', form_data_no_weight)
        print(f"   Response status: {response.status_code}")
        if response.status_code == 200:
            # Check for form errors
            if hasattr(response, 'context') and response.context:
                form = response.context.get('form')
                if form and form.errors:
                    print(f"   [OK] Form validation caught missing weight_kg: {form.errors}")
                else:
                    print("   [ERROR] No form validation errors shown")
    except Exception as e:
        print(f"   [ERROR] Exception: {e}")
    
    # Test 4: Check model field definition
    print("\n4. Checking model field definition...")
    field = FoodDonation._meta.get_field('weight_kg')
    print(f"   Field type: {type(field).__name__}")
    print(f"   Null allowed: {field.null}")
    print(f"   Blank allowed: {field.blank}")
    print(f"   Default value: {field.default}")
    
    print("\n" + "=" * 50)

if __name__ == '__main__':
    test_donation_form_submission()
