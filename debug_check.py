#!/usr/bin/env python
"""
Minimal debug script to identify Django issues
"""

print("=== DJANGO DEBUG CHECK ===")

try:
    print("1. Testing Python imports...")
    import os
    import sys
    print("   ✓ Basic Python imports work")
    
    print("2. Testing Django import...")
    import django
    print(f"   ✓ Django {django.get_version()} imported successfully")
    
    print("3. Setting up Django...")
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
    django.setup()
    print("   ✓ Django setup completed")
    
    print("4. Testing models...")
    from django.contrib.auth import get_user_model
    from ngos.models import NGOProfile
    User = get_user_model()
    print(f"   ✓ User model: {User}")
    print(f"   ✓ NGO model: {NGOProfile}")
    
    print("5. Testing database connection...")
    user_count = User.objects.count()
    ngo_count = NGOProfile.objects.count()
    print(f"   ✓ Users in DB: {user_count}")
    print(f"   ✓ NGOs in DB: {ngo_count}")
    
    print("6. Testing URL patterns...")
    from django.urls import reverse
    home_url = reverse('home')
    print(f"   ✓ Home URL: {home_url}")
    
    print("\n=== ALL CHECKS PASSED ===")
    print("Django is working correctly!")
    
except ImportError as e:
    print(f"   ✗ Import Error: {e}")
    print("   → Check if Django is installed: pip install django")
    
except Exception as e:
    print(f"   ✗ Error: {type(e).__name__}: {e}")
    print(f"   → Check the error details above")
    
    # Print more details for debugging
    import traceback
    print("\nFull traceback:")
    traceback.print_exc()