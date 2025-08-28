#!/usr/bin/env python
"""
Update existing donations with AI spoilage predictions
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from donations.models import FoodDonation
from donations.ai_spoilage_predictor import spoilage_predictor

def update_all_donations():
    """Update all existing donations with AI predictions"""
    print("Updating existing donations with AI spoilage predictions...")
    
    donations = FoodDonation.objects.filter(status='available')
    updated_count = 0
    
    for donation in donations:
        try:
            # Update AI prediction
            prediction = donation.update_ai_prediction()
            
            print(f"[OK] Updated {donation.title}")
            print(f"  - Predicted spoilage: {prediction['spoilage_time']}")
            print(f"  - Urgency level: {prediction['urgency_level']}")
            print(f"  - Hours remaining: {prediction['hours_remaining']:.1f}")
            print()
            
            updated_count += 1
            
        except Exception as e:
            print(f"[ERROR] Error updating {donation.title}: {e}")
    
    print(f"Successfully updated {updated_count} donations with AI predictions!")

if __name__ == '__main__':
    update_all_donations()
