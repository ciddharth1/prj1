#!/usr/bin/env python
"""
Test script to verify admin registration
"""

import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib import admin
from volunteer_management.models import Volunteer, ServiceZone, VolunteerTask, TaskAssignment, Notification

def test_admin_registration():
    """Test if models are properly registered in admin"""
    print("Testing Admin Registration...")
    
    # Check if models are registered
    registered_models = admin.site._registry
    
    models_to_check = [Volunteer, ServiceZone, VolunteerTask, TaskAssignment, Notification]
    
    for model in models_to_check:
        if model in registered_models:
            print(f"[OK] {model.__name__} is registered in admin")
        else:
            print(f"[ERROR] {model.__name__} is NOT registered in admin")
    
    # Check admin URLs
    print("\nAdmin URLs:")
    for model, admin_class in registered_models.items():
        if model._meta.app_label == 'volunteer_management':
            url = f"/admin/{model._meta.app_label}/{model._meta.model_name}/"
            print(f"  {model.__name__}: {url}")
    
    return True

if __name__ == "__main__":
    test_admin_registration()