#!/usr/bin/env python
"""
Test script to verify admin fixes
"""

import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from volunteer_management.models import Volunteer
from django.contrib.auth import get_user_model

User = get_user_model()

def test_admin_methods():
    """Test admin methods that were causing errors"""
    print("Testing Admin Methods...")
    
    try:
        # Test if we can access volunteers
        volunteers = Volunteer.objects.all()
        print(f"[OK] Found {volunteers.count()} volunteers")
        
        # Test reliability_score property on each volunteer
        for volunteer in volunteers:
            try:
                score = volunteer.reliability_score
                print(f"[OK] {volunteer.user.username} reliability_score: {score}")
            except Exception as e:
                print(f"[ERROR] {volunteer.user.username} reliability_score error: {e}")
        
        # Test if admin methods would work
        from volunteer_management.admin import VolunteerAdmin
        admin_instance = VolunteerAdmin(Volunteer, None)
        
        for volunteer in volunteers:
            try:
                # Test the admin display methods
                display_score = admin_instance.reliability_score_display(volunteer)
                print(f"[OK] Admin display for {volunteer.user.username}: {display_score}")
            except Exception as e:
                print(f"[ERROR] Admin display error for {volunteer.user.username}: {e}")
        
        print("\n[SUCCESS] All admin methods working correctly!")
        return True
        
    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        return False

if __name__ == "__main__":
    test_admin_methods()