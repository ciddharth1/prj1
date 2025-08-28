#!/usr/bin/env python
"""
Test script to check API endpoints and backend connectivity
"""
import os
import django
import requests

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()

def test_api_endpoints():
    """Test all API endpoints for connectivity"""
    print("=== Testing API Endpoints ===")
    
    client = Client()
    base_url = 'http://127.0.0.1:8000'
    
    # Test main endpoints
    endpoints = [
        '/',
        '/donations/',
        '/donations/add/',
        '/beneficiaries/',
        '/ngos/',
        '/volunteers/',
        '/accounts/login/',
        '/admin/',
    ]
    
    results = {}
    
    for endpoint in endpoints:
        try:
            response = client.get(endpoint)
            results[endpoint] = {
                'status': response.status_code,
                'working': response.status_code in [200, 302, 301]
            }
            status_symbol = 'OK' if results[endpoint]['working'] else 'FAIL'
            print(f"{endpoint}: {response.status_code} {status_symbol}")
        except Exception as e:
            results[endpoint] = {
                'status': 'ERROR',
                'error': str(e),
                'working': False
            }
            print(f"{endpoint}: ERROR - {e}")
    
    return results

def test_donation_api():
    """Test donation-specific API endpoints"""
    print("\n=== Testing Donation API ===")
    
    client = Client()
    
    # Create test user
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    client.force_login(user)
    
    # Test donation expiry endpoint
    try:
        response = client.post('/donations/expire/1/', 
                             data='{"expired": true}', 
                             content_type='application/json')
        print(f"Donation expiry API: {response.status_code}")
    except Exception as e:
        print(f"Donation expiry API: ERROR - {e}")

def check_external_apis():
    """Check external API connectivity"""
    print("\n=== Testing External APIs ===")
    
    # Test OpenWeatherMap API (if configured)
    try:
        from django.conf import settings
        api_key = getattr(settings, 'OPENWEATHER_API_KEY', None)
        if api_key:
            url = f"http://api.openweathermap.org/data/2.5/weather?lat=28.6139&lon=77.2090&appid={api_key}"
            response = requests.get(url, timeout=5)
            status_symbol = 'OK' if response.status_code == 200 else 'FAIL'
            print(f"OpenWeatherMap API: {response.status_code} {status_symbol}")
        else:
            print("OpenWeatherMap API: Not configured")
    except Exception as e:
        print(f"OpenWeatherMap API: ERROR - {e}")
    
    # Test Google Maps API (basic check)
    try:
        google_api_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', None)
        if google_api_key:
            print(f"Google Maps API: Configured OK")
        else:
            print("Google Maps API: Not configured")
    except Exception as e:
        print(f"Google Maps API: ERROR - {e}")

def check_database_connectivity():
    """Check database connectivity"""
    print("\n=== Testing Database Connectivity ===")
    
    try:
        from donations.models import FoodDonation
        from ngos.models import NGOProfile
        from beneficiaries.models import Beneficiary
        
        donation_count = FoodDonation.objects.count()
        ngo_count = NGOProfile.objects.count()
        beneficiary_count = Beneficiary.objects.count()
        
        print(f"Donations: {donation_count} records OK")
        print(f"NGOs: {ngo_count} records OK")
        print(f"Beneficiaries: {beneficiary_count} records OK")
        
        return True
    except Exception as e:
        print(f"Database connectivity: ERROR - {e}")
        return False

if __name__ == '__main__':
    print("Testing API and Backend Connectivity...\n")
    
    # Test all endpoints
    endpoint_results = test_api_endpoints()
    
    # Test donation API
    test_donation_api()
    
    # Test external APIs
    check_external_apis()
    
    # Test database
    db_working = check_database_connectivity()
    
    # Summary
    print("\n=== SUMMARY ===")
    working_endpoints = sum(1 for r in endpoint_results.values() if r['working'])
    total_endpoints = len(endpoint_results)
    
    print(f"Endpoints working: {working_endpoints}/{total_endpoints}")
    print(f"Database: {'OK' if db_working else 'FAIL'}")
    
    if working_endpoints == total_endpoints and db_working:
        print("All systems operational")
    else:
        print("Some systems need attention")
