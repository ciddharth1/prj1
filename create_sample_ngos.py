#!/usr/bin/env python
"""
Create sample NGO data
"""

import os
import sys
import django

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from ngos.models import NGOProfile

User = get_user_model()

def create_sample_ngos():
    print("Creating sample NGOs...")
    
    # NGO 1: Community Food Bank
    user1, created = User.objects.get_or_create(
        username='community_food_bank',
        defaults={'email': 'contact@communityfoodbank.org', 'user_type': 'ngo'}
    )
    
    ngo1, created = NGOProfile.objects.get_or_create(
        user=user1,
        defaults={
            'organization_name': 'Community Food Bank',
            'description': 'Dedicated to providing food security to vulnerable families in urban areas.',
            'contact_person': 'Sarah Johnson',
            'phone_number': '+1-555-0123',
            'email': 'contact@communityfoodbank.org',
            'address': '123 Main Street, Downtown, City',
            'latitude': 28.6139,
            'longitude': 77.2090,
            'website': 'https://communityfoodbank.org',
            'is_verified': True,
            'is_active': True
        }
    )
    print(f"[OK] Created: {ngo1.organization_name}")
    
    # NGO 2: Rural Aid Foundation
    user2, created = User.objects.get_or_create(
        username='rural_aid_foundation',
        defaults={'email': 'info@ruralaid.org', 'user_type': 'ngo'}
    )
    
    ngo2, created = NGOProfile.objects.get_or_create(
        user=user2,
        defaults={
            'organization_name': 'Rural Aid Foundation',
            'description': 'Supporting rural communities with food distribution and sustainable agriculture programs.',
            'contact_person': 'Michael Chen',
            'phone_number': '+1-555-0456',
            'email': 'info@ruralaid.org',
            'address': '456 Rural Road, Countryside, State',
            'latitude': 28.7041,
            'longitude': 77.1025,
            'website': 'https://ruralaid.org',
            'is_verified': True,
            'is_active': True
        }
    )
    print(f"[OK] Created: {ngo2.organization_name}")
    
    print("Sample NGOs created successfully!")

if __name__ == "__main__":
    create_sample_ngos()