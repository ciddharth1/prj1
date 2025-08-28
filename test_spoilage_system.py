#!/usr/bin/env python
"""
Test the spoilage system functionality
"""
import os
import django
import requests

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.test import Client
from donations.models import FoodDonation

def test_dashboard_access():
    """Test if dashboard loads without errors"""
    print("Testing dashboard access...")
    client = Client()
    
    # Login as admin
    login_success = client.login(username='admin', password='admin123')
    print(f"Admin login: {login_success}")
    
    if login_success:
        response = client.get('/donations/')
        print(f"Dashboard status: {response.status_code}")
        
        if response.status_code == 200:
            print("Dashboard loads successfully")
            # Check if context variables are present
            context = response.context
            if context:
                print(f"Total donations: {context.get('total_donations', 'N/A')}")
                print(f"Critical count: {context.get('critical_count', 'N/A')}")
                print(f"Expired count: {context.get('expired_count', 'N/A')}")
                print(f"Urgent donations: {len(context.get('urgent_donations', []))}")
            else:
                print("No context data available")
        else:
            print(f"Dashboard failed to load: {response.status_code}")
            print(response.content.decode()[:500])
    else:
        print("Login failed")

def test_donation_models():
    """Test donation model methods"""
    print("\nTesting donation models...")
    
    donations = FoodDonation.objects.filter(status='available')[:3]
    
    for donation in donations:
        print(f"\nDonation: {donation.title}")
        print(f"  - AI predicted spoilage: {donation.ai_predicted_spoilage}")
        print(f"  - Urgency level: {donation.spoilage_urgency_level}")
        
        try:
            countdown_data = donation.expiry_countdown_data
            print(f"  - Countdown data: {countdown_data}")
        except Exception as e:
            print(f"  - Error getting countdown data: {e}")

def test_ai_predictor():
    """Test AI predictor directly"""
    print("\nTesting AI predictor...")
    
    try:
        from donations.ai_spoilage_predictor import spoilage_predictor
        from datetime import datetime
        
        prediction = spoilage_predictor.predict_spoilage_time(
            food_type='prepared_food',
            food_subtype='rice',
            temperature='refrigerated',
            packaging='sealed',
            weight_kg=2.0,
            upload_time=datetime.now()
        )
        
        print("AI Predictor working:")
        print(f"  - Spoilage time: {prediction['spoilage_time']}")
        print(f"  - Hours remaining: {prediction['hours_remaining']:.1f}")
        print(f"  - Urgency level: {prediction['urgency_level']}")
        print(f"  - Urgency color: {prediction['urgency_color']}")
        
    except Exception as e:
        print(f"AI Predictor error: {e}")

def main():
    print("SPOILAGE SYSTEM TEST")
    print("=" * 50)
    
    test_dashboard_access()
    test_donation_models()
    test_ai_predictor()
    
    print("\n" + "=" * 50)
    print("TEST COMPLETE")

if __name__ == '__main__':
    main()
