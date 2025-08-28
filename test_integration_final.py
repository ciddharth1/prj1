#!/usr/bin/env python
"""
Final integration test without Unicode issues
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from donations.models import FoodDonation
import json

User = get_user_model()

def test_complete_integration():
    """Test complete frontend-backend integration"""
    print("COMPLETE FRONTEND-BACKEND INTEGRATION TEST")
    print("=" * 60)
    
    client = Client()
    client.login(username='admin', password='admin123')
    
    success_count = 0
    total_tests = 8
    
    # Test 1: Dashboard with AI timers
    print("1. Testing dashboard with AI timers...")
    response = client.get('/donations/')
    if response.status_code == 200:
        content = response.content.decode()
        has_timers = 'spoilage-timer' in content
        has_js = 'SpoilageTimer' in content
        has_data = 'data-expiry' in content
        
        if has_timers and has_js and has_data:
            print("   [OK] Dashboard AI timers fully integrated")
            success_count += 1
        else:
            print(f"   [ERROR] Missing: timers={has_timers}, js={has_js}, data={has_data}")
    else:
        print(f"   [ERROR] Dashboard failed: {response.status_code}")
    
    # Test 2: API endpoints working
    print("\n2. Testing API endpoints...")
    api_success = True
    endpoints = [
        '/volunteers/api/volunteer-locations/',
        '/volunteers/api/task-locations/',
        '/ngos/api/ngo-map-data/'
    ]
    
    for endpoint in endpoints:
        response = client.get(endpoint)
        if response.status_code != 200:
            api_success = False
            print(f"   [ERROR] {endpoint} failed: {response.status_code}")
    
    if api_success:
        print("   [OK] All API endpoints working")
        success_count += 1
    
    # Test 3: Form submission with AI fields
    print("\n3. Testing form submission with AI fields...")
    form_data = {
        'title': 'Final Integration Test',
        'description': 'Testing complete integration',
        'category': 'vegetarian',
        'food_type': 'fruits',
        'food_subtype': 'apple',
        'quantity': '2 kg',
        'weight_kg': 1.0,
        'cooking_time': '2025-08-23T13:00',
        'expiration_date': '2025-08-24T13:00',
        'storage_temperature': 'refrigerated',
        'packaging_condition': 'sealed',
        'location_name': 'Final Test Kitchen',
        'latitude': 28.6139,
        'longitude': 77.2090
    }
    
    response = client.post('/donations/add/', form_data)
    if response.status_code in [200, 302]:
        # Check if donation was created with AI prediction
        new_donation = FoodDonation.objects.filter(title='Final Integration Test').first()
        if new_donation and new_donation.ai_predicted_spoilage:
            print("   [OK] Form submission with AI prediction working")
            success_count += 1
        else:
            print("   [ERROR] AI prediction not generated")
    else:
        print(f"   [ERROR] Form submission failed: {response.status_code}")
    
    # Test 4: Real-time countdown data
    print("\n4. Testing real-time countdown data...")
    donations = FoodDonation.objects.filter(
        status='available',
        ai_predicted_spoilage__isnull=False
    )[:3]
    
    countdown_working = True
    for donation in donations:
        try:
            countdown_data = donation.expiry_countdown_data
            required_keys = ['hours', 'minutes', 'urgency_level', 'urgency_color']
            if not all(key in countdown_data for key in required_keys):
                countdown_working = False
        except:
            countdown_working = False
    
    if countdown_working:
        print("   [OK] Real-time countdown data working")
        success_count += 1
    else:
        print("   [ERROR] Countdown data incomplete")
    
    # Test 5: Urgency level system
    print("\n5. Testing urgency level system...")
    critical_count = FoodDonation.objects.filter(spoilage_urgency_level='critical').count()
    urgent_count = FoodDonation.objects.filter(spoilage_urgency_level='urgent').count()
    moderate_count = FoodDonation.objects.filter(spoilage_urgency_level='moderate').count()
    
    print(f"   Critical: {critical_count}, Urgent: {urgent_count}, Moderate: {moderate_count}")
    
    if critical_count + urgent_count + moderate_count > 0:
        print("   [OK] Urgency level system working")
        success_count += 1
    else:
        print("   [ERROR] No urgency levels assigned")
    
    # Test 6: Static files serving
    print("\n6. Testing static files serving...")
    css_response = client.get('/static/css/style.css')
    js_response = client.get('/static/js/main.js')
    
    if css_response.status_code == 200 and js_response.status_code == 200:
        print("   [OK] Static files serving properly")
        success_count += 1
    else:
        print("   [ERROR] Static files not serving")
    
    # Test 7: Database integration
    print("\n7. Testing database integration...")
    total_donations = FoodDonation.objects.count()
    donations_with_ai = FoodDonation.objects.exclude(ai_predicted_spoilage__isnull=True).count()
    
    if donations_with_ai == total_donations and total_donations > 0:
        print(f"   [OK] All {total_donations} donations have AI predictions")
        success_count += 1
    else:
        print(f"   [ERROR] {donations_with_ai}/{total_donations} donations have AI predictions")
    
    # Test 8: Template rendering
    print("\n8. Testing template rendering...")
    pages = ['/', '/accounts/register/', '/beneficiaries/']
    template_success = True
    
    for page in pages:
        response = client.get(page)
        if response.status_code not in [200, 302]:
            template_success = False
    
    if template_success:
        print("   [OK] All templates rendering correctly")
        success_count += 1
    else:
        print("   [ERROR] Some templates not rendering")
    
    # Final summary
    print("\n" + "=" * 60)
    print("INTEGRATION TEST SUMMARY")
    print("=" * 60)
    print(f"Tests passed: {success_count}/{total_tests}")
    print(f"Success rate: {(success_count/total_tests)*100:.1f}%")
    
    if success_count == total_tests:
        print("\nSUCCESS: COMPLETE FRONTEND-BACKEND INTEGRATION WORKING!")
        print("\nYour system now has:")
        print("- AI-powered spoilage prediction")
        print("- Real-time countdown timers")
        print("- Color-coded urgency levels")
        print("- Complete form submission flow")
        print("- Working API endpoints")
        print("- Proper static file serving")
        print("- Full database integration")
        
        print("\nACCESS YOUR SYSTEM:")
        print("Dashboard: http://127.0.0.1:8000/donations/")
        print("Add Donation: http://127.0.0.1:8000/donations/add/")
        print("Login: admin/admin123")
        
    elif success_count >= 6:
        print("\nMOSTLY WORKING: Minor issues remain but core functionality operational")
    else:
        print("\nNEEDS ATTENTION: Major integration issues found")
    
    return success_count == total_tests

if __name__ == '__main__':
    test_complete_integration()
