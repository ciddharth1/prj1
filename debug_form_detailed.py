#!/usr/bin/env python
"""
Debug form submission in detail to find the exact issue
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from donations.models import FoodDonation
from donations.forms import FoodDonationForm

User = get_user_model()

def debug_form_submission():
    """Debug form submission step by step"""
    print("DETAILED FORM SUBMISSION DEBUG")
    print("=" * 50)
    
    client = Client()
    client.login(username='admin', password='admin123')
    
    # Test form validation directly
    print("1. Testing form validation directly...")
    form_data = {
        'title': 'Debug Test Donation',
        'description': 'Testing form validation',
        'category': 'vegetarian',
        'food_type': 'fruits',
        'food_subtype': 'apple',
        'quantity': '3 pieces',
        'weight_kg': '1.5',
        'cooking_time': '2025-08-23T12:00',
        'expiration_date': '2025-08-24T12:00',
        'storage_temperature': 'refrigerated',
        'packaging_condition': 'sealed',
        'location_name': 'Debug Kitchen',
        'latitude': '28.6139',
        'longitude': '77.2090'
    }
    
    form = FoodDonationForm(data=form_data)
    if form.is_valid():
        print("   [OK] Form validation passed")
        print(f"   Cleaned data: {form.cleaned_data}")
    else:
        print(f"   [ERROR] Form validation failed: {form.errors}")
        return
    
    # Test manual donation creation
    print("\n2. Testing manual donation creation...")
    try:
        admin_user = User.objects.get(username='admin')
        donation = FoodDonation(
            donor=admin_user,
            title='Manual Debug Donation',
            description='Testing manual creation',
            category='vegetarian',
            quantity='2 pieces',
            weight_kg=1.0,
            cooking_time='2025-08-23T12:00:00+00:00',
            expiration_date='2025-08-24T12:00:00+00:00',
            location_name='Manual Kitchen',
            latitude=28.6139,
            longitude=77.2090
        )
        donation.save()
        print(f"   [OK] Manual donation created with ID: {donation.id}")
        
        # Clean up
        donation.delete()
        
    except Exception as e:
        print(f"   [ERROR] Manual creation failed: {e}")
    
    # Test form.save()
    print("\n3. Testing form.save()...")
    try:
        form = FoodDonationForm(data=form_data)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.donor = admin_user
            print(f"   Form created donation object: {donation}")
            print(f"   Weight_kg value: {donation.weight_kg}")
            
            donation.save()
            print(f"   [OK] Form.save() successful with ID: {donation.id}")
            
            # Clean up
            donation.delete()
            
    except Exception as e:
        print(f"   [ERROR] Form.save() failed: {e}")
    
    # Test actual POST request with debugging
    print("\n4. Testing actual POST request...")
    
    # First get the form page to get CSRF token
    get_response = client.get('/donations/add/')
    
    # Submit with proper data
    post_data = form_data.copy()
    
    try:
        post_response = client.post('/donations/add/', post_data, follow=True)
        print(f"   POST response status: {post_response.status_code}")
        
        if post_response.status_code == 200:
            # Check if there are form errors in the response
            if hasattr(post_response, 'context') and post_response.context:
                form_in_response = post_response.context.get('form')
                if form_in_response and hasattr(form_in_response, 'errors') and form_in_response.errors:
                    print(f"   [ERROR] Form errors in response: {form_in_response.errors}")
                else:
                    print("   [INFO] No form errors in response")
            
            # Check if donation was actually created
            donation = FoodDonation.objects.filter(title='Debug Test Donation').first()
            if donation:
                print(f"   [OK] Donation found in database: {donation.id}")
            else:
                print("   [ERROR] Donation not found in database")
        
    except Exception as e:
        print(f"   [ERROR] POST request failed: {e}")
    
    print("\n" + "=" * 50)

if __name__ == '__main__':
    debug_form_submission()
