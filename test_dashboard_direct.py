#!/usr/bin/env python
"""
Test dashboard directly by accessing the view
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.http import HttpRequest
from django.contrib.auth import get_user_model
from donations.views import dashboard

User = get_user_model()

def test_dashboard_view():
    """Test dashboard view directly"""
    print("Testing dashboard view directly...")
    
    # Create a mock request
    request = HttpRequest()
    request.method = 'GET'
    
    # Get admin user
    admin_user = User.objects.filter(username='admin').first()
    if not admin_user:
        print("Admin user not found")
        return
    
    request.user = admin_user
    
    try:
        response = dashboard(request)
        print(f"Response status: {response.status_code}")
        
        # Check if it's a template response with context
        if hasattr(response, 'context_data'):
            context = response.context_data
            print(f"Context keys: {list(context.keys())}")
            print(f"Total donations: {context.get('total_donations')}")
            print(f"Critical count: {context.get('critical_count')}")
            print(f"Expired count: {context.get('expired_count')}")
        else:
            print("No context data in response")
            
    except Exception as e:
        print(f"Error calling dashboard view: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_dashboard_view()
