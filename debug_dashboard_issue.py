#!/usr/bin/env python
"""
Debug dashboard issues by testing all components
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.test import Client
from donations.models import FoodDonation
from donations.ai_spoilage_predictor import spoilage_predictor

def test_complete_flow():
    """Test the complete flow from login to dashboard display"""
    print("DEBUGGING DASHBOARD ISSUES")
    print("=" * 50)
    
    client = Client()
    
    # Test 1: Login
    print("1. Testing login...")
    login_response = client.post('/accounts/login/', {
        'username': 'admin',
        'password': 'admin123'
    })
    print(f"   Login response: {login_response.status_code}")
    
    # Test 2: Dashboard access
    print("\n2. Testing dashboard access...")
    dashboard_response = client.get('/donations/')
    print(f"   Dashboard response: {dashboard_response.status_code}")
    
    if dashboard_response.status_code != 200:
        print(f"   Error content: {dashboard_response.content.decode()[:500]}")
        return
    
    # Test 3: Check donations exist
    print("\n3. Checking donations...")
    donations = FoodDonation.objects.filter(status='available')
    print(f"   Available donations: {donations.count()}")
    
    # Test 4: Check AI predictions
    print("\n4. Testing AI predictions...")
    for i, donation in enumerate(donations[:3]):
        print(f"   Donation {i+1}: {donation.title}")
        print(f"     - AI spoilage: {donation.ai_predicted_spoilage}")
        print(f"     - Urgency: {donation.spoilage_urgency_level}")
        
        try:
            countdown = donation.expiry_countdown_data
            print(f"     - Countdown: {countdown['hours']}h {countdown['minutes']}m")
            print(f"     - Urgency level: {countdown['urgency_level']}")
        except Exception as e:
            print(f"     - Countdown error: {e}")
    
    # Test 5: Check template content
    print("\n5. Checking template content...")
    content = dashboard_response.content.decode()
    
    # Look for key elements
    has_spoilage_timer = 'spoilage-timer' in content
    has_urgency_classes = 'urgency-' in content
    has_javascript = 'SpoilageTimer' in content
    has_countdown_data = 'data-expiry' in content
    
    print(f"   Has spoilage timer elements: {has_spoilage_timer}")
    print(f"   Has urgency classes: {has_urgency_classes}")
    print(f"   Has JavaScript timer: {has_javascript}")
    print(f"   Has countdown data: {has_countdown_data}")
    
    # Test 6: Check for errors in template
    print("\n6. Checking for template errors...")
    if 'error' in content.lower() or 'exception' in content.lower():
        print("   Template contains errors!")
        # Find error section
        error_start = content.lower().find('error')
        if error_start != -1:
            print(f"   Error context: {content[error_start:error_start+200]}")
    else:
        print("   No obvious template errors found")
    
    # Test 7: Manual timer test
    print("\n7. Testing timer functionality manually...")
    try:
        from datetime import datetime, timedelta
        from django.utils import timezone
        
        # Create a test donation with short expiry
        test_expiry = timezone.now() + timedelta(hours=2)  # 2 hours from now
        
        print(f"   Test expiry time: {test_expiry}")
        print(f"   Current time: {timezone.now()}")
        
        # Calculate what the timer should show
        time_diff = test_expiry - timezone.now()
        hours = int(time_diff.total_seconds() // 3600)
        minutes = int((time_diff.total_seconds() % 3600) // 60)
        
        print(f"   Expected timer display: {hours}h {minutes}m")
        
    except Exception as e:
        print(f"   Timer test error: {e}")

if __name__ == '__main__':
    test_complete_flow()
