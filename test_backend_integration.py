#!/usr/bin/env python
"""
Test backend integration and identify issues
"""
import os
import django
import requests
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from donations.models import FoodDonation
from django.urls import reverse

User = get_user_model()

def test_backend_integration():
    """Test all backend components and API integration"""
    print("BACKEND INTEGRATION DIAGNOSIS")
    print("=" * 50)
    
    client = Client()
    issues = []
    
    # Test 1: Server connectivity
    print("1. Testing server connectivity...")
    try:
        response = client.get('/')
        if response.status_code == 200:
            print("   [OK] Server responding")
        else:
            print(f"   [ERROR] Server error: {response.status_code}")
            issues.append("Server not responding properly")
    except Exception as e:
        print(f"   [ERROR] Server connection failed: {e}")
        issues.append(f"Server connection error: {e}")
    
    # Test 2: Authentication backend
    print("\n2. Testing authentication backend...")
    try:
        login_response = client.post('/accounts/login/', {
            'username': 'admin',
            'password': 'admin123'
        })
        if login_response.status_code in [200, 302]:
            print("   [OK] Authentication backend working")
        else:
            print(f"   [ERROR] Auth backend issue: {login_response.status_code}")
            issues.append("Authentication backend not working")
    except Exception as e:
        print(f"   [ERROR] Auth backend error: {e}")
        issues.append(f"Authentication error: {e}")
    
    # Test 3: Database connectivity
    print("\n3. Testing database connectivity...")
    try:
        donation_count = FoodDonation.objects.count()
        user_count = User.objects.count()
        print(f"   [OK] Database connected - {donation_count} donations, {user_count} users")
    except Exception as e:
        print(f"   [ERROR] Database connection failed: {e}")
        issues.append(f"Database error: {e}")
    
    # Test 4: API endpoints
    print("\n4. Testing API endpoints...")
    client.login(username='admin', password='admin123')
    
    api_endpoints = [
        '/volunteers/api/volunteer-locations/',
        '/volunteers/api/task-locations/',
        '/ngos/api/ngo-map-data/',
    ]
    
    for endpoint in api_endpoints:
        try:
            response = client.get(endpoint)
            if response.status_code == 200:
                print(f"   [OK] {endpoint}")
            else:
                print(f"   [ERROR] {endpoint} - Status: {response.status_code}")
                issues.append(f"API endpoint {endpoint} not working")
        except Exception as e:
            print(f"   [ERROR] {endpoint} - Error: {e}")
            issues.append(f"API endpoint {endpoint} error: {e}")
    
    # Test 5: Form submission backend
    print("\n5. Testing form submission backend...")
    try:
        form_data = {
            'title': 'Backend Test Donation',
            'description': 'Testing backend integration',
            'category': 'vegetarian',
            'food_type': 'fruits',
            'food_subtype': 'apple',
            'quantity': '5 kg',
            'weight_kg': 2.5,
            'cooking_time': '2025-08-23T10:00',
            'expiration_date': '2025-08-24T10:00',
            'storage_temperature': 'refrigerated',
            'packaging_condition': 'sealed',
            'location_name': 'Backend Test Kitchen',
            'latitude': 28.6139,
            'longitude': 77.2090
        }
        
        response = client.post('/donations/add/', form_data)
        if response.status_code in [200, 302]:
            print("   [OK] Form submission backend working")
        else:
            print(f"   [ERROR] Form submission failed: {response.status_code}")
            issues.append("Form submission backend not working")
    except Exception as e:
        print(f"   [ERROR] Form submission error: {e}")
        issues.append(f"Form submission error: {e}")
    
    # Test 6: Static files serving
    print("\n6. Testing static files serving...")
    try:
        response = client.get('/static/css/style.css')
        if response.status_code == 200:
            print("   [OK] Static files serving")
        else:
            print(f"   [ERROR] Static files not serving: {response.status_code}")
            issues.append("Static files not serving properly")
    except Exception as e:
        print(f"   [ERROR] Static files error: {e}")
        issues.append(f"Static files error: {e}")
    
    # Test 7: Template rendering
    print("\n7. Testing template rendering...")
    try:
        response = client.get('/donations/')
        if response.status_code == 200:
            content = response.content.decode()
            if 'spoilage-timer' in content and 'SpoilageTimer' in content:
                print("   [OK] Templates rendering with JavaScript")
            else:
                print("   [ERROR] Templates missing JavaScript integration")
                issues.append("JavaScript not properly integrated in templates")
        else:
            print(f"   [ERROR] Template rendering failed: {response.status_code}")
            issues.append("Template rendering not working")
    except Exception as e:
        print(f"   [ERROR] Template rendering error: {e}")
        issues.append(f"Template rendering error: {e}")
    
    # Summary
    print("\n" + "=" * 50)
    print("BACKEND INTEGRATION SUMMARY")
    print("=" * 50)
    
    if not issues:
        print("✅ ALL BACKEND COMPONENTS WORKING!")
        print("\nBackend is fully integrated and operational.")
        return True
    else:
        print(f"❌ FOUND {len(issues)} INTEGRATION ISSUES:")
        for i, issue in enumerate(issues, 1):
            print(f"   {i}. {issue}")
        return False

if __name__ == '__main__':
    test_backend_integration()
