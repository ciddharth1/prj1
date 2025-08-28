#!/usr/bin/env python
"""
Test script to debug donation form backend issues
"""
import os
import django
from decimal import Decimal
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

User = get_user_model()

def test_donation_form_backend():
    """Test the donation form backend via HTTP requests"""
    print("=== Testing Donation Form Backend ===")
    
    # Create test client
    client = Client()
    
    # Create or get test user
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    # Login user
    client.force_login(user)
    
    # Test GET request first
    get_response = client.get('/donations/add/')
    print(f"GET /donations/add/ status: {get_response.status_code}")
    
    if get_response.status_code != 200:
        print(f"GET request failed: {get_response.content}")
        return False
    
    # Prepare form data
    form_data = {
        'title': 'Test Backend Donation',
        'description': 'Testing backend functionality',
        'category': 'vegetarian',
        'food_type': 'prepared_food',
        'food_subtype': 'rice',
        'quantity': '5 servings',
        'weight_kg': '2.5',
        'cooking_time': (timezone.now() - timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M'),
        'expiration_date': (timezone.now() + timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M'),
        'storage_temperature': 'refrigerated',
        'packaging_condition': 'sealed',
        'location_name': 'Test Kitchen Backend',
        'latitude': '28.6139',
        'longitude': '77.2090',
    }
    
    print(f"Form data: {form_data}")
    
    # Test POST request
    post_response = client.post('/donations/add/', data=form_data)
    print(f"POST /donations/add/ status: {post_response.status_code}")
    
    if post_response.status_code == 302:
        print(f"Form submitted successfully, redirected to: {post_response.url}")
        return True
    elif post_response.status_code == 200:
        print("Form returned 200 - likely has validation errors")
        # Check for form errors in response content
        content = post_response.content.decode('utf-8')
        if 'errorlist' in content:
            print("Form validation errors found in response")
        return False
    else:
        print(f"Unexpected response: {post_response.status_code}")
        print(f"Response content: {post_response.content}")
        return False

def test_form_validation_errors():
    """Test form with invalid data to see error handling"""
    print("\n=== Testing Form Validation Errors ===")
    
    client = Client()
    
    # Get or create user
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    client.force_login(user)
    
    # Submit form with missing required fields
    invalid_data = {
        'title': 'Test',
        'description': 'Test',
        'category': 'vegetarian',
        'quantity': '1 kg',
        # Missing weight_kg, cooking_time, expiration_date, etc.
    }
    
    response = client.post('/donations/add/', data=invalid_data)
    print(f"Invalid form submission status: {response.status_code}")
    
    if response.status_code == 200:
        content = response.content.decode('utf-8')
        if 'errorlist' in content:
            print("Validation errors properly displayed")
        else:
            print("No validation errors found - this might be an issue")
    
    return response.status_code == 200

if __name__ == '__main__':
    success1 = test_donation_form_backend()
    success2 = test_form_validation_errors()
    
    if success1:
        print("\nBackend form submission working correctly")
    else:
        print("\nBackend form submission has issues")
