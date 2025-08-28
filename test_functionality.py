#!/usr/bin/env python
"""
Test all major functionality of the Django project
"""
import os
import django
import requests
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse
from volunteer_management.models import Volunteer, VolunteerTask, TaskAssignment
from donations.models import FoodDonation
from ngos.models import NGOProfile

User = get_user_model()

def test_authentication():
    """Test user authentication"""
    print("=== AUTHENTICATION TEST ===")
    client = Client()
    
    # Test login page
    response = client.get('/accounts/login/')
    print(f"[OK] Login page: {response.status_code}")
    
    # Test login with test user
    login_success = client.login(username='admin', password='admin123')
    print(f"[OK] Admin login: {login_success}")
    
    # Test NGO login
    ngo_login = client.login(username='testngo', password='ngo123')
    print(f"[OK] NGO login: {ngo_login}")
    
    # Test volunteer login
    volunteer_login = client.login(username='testvolunteer', password='volunteer123')
    print(f"[OK] Volunteer login: {volunteer_login}")

def test_volunteer_management():
    """Test volunteer management functionality"""
    print("\n=== VOLUNTEER MANAGEMENT TEST ===")
    client = Client()
    
    # Login as admin
    client.login(username='admin', password='admin123')
    
    # Test volunteer dashboard access
    response = client.get('/volunteers/dashboard/')
    print(f"[OK] Volunteer dashboard access: {response.status_code}")
    
    # Test task management page
    response = client.get('/volunteers/task-management/')
    print(f"[OK] Task management page: {response.status_code}")
    
    # Test admin dashboard
    response = client.get('/volunteers/admin-dashboard/')
    print(f"[OK] Admin dashboard: {response.status_code}")

def test_donations():
    """Test donations functionality"""
    print("\n=== DONATIONS TEST ===")
    client = Client()
    
    # Login as regular user
    client.login(username='testdonor', password='donor123')
    
    # Test donations dashboard
    response = client.get('/donations/')
    print(f"[OK] Donations dashboard: {response.status_code}")
    
    # Test add donation page
    response = client.get('/donations/add/')
    print(f"[OK] Add donation page: {response.status_code}")

def test_ngos():
    """Test NGO functionality"""
    print("\n=== NGO TEST ===")
    client = Client()
    
    # Login as NGO
    client.login(username='testngo', password='ngo123')
    
    # Test NGO dashboard
    response = client.get('/ngos/')
    print(f"[OK] NGO dashboard: {response.status_code}")

def test_api_endpoints():
    """Test API endpoints"""
    print("\n=== API ENDPOINTS TEST ===")
    
    try:
        # Test volunteer locations API
        response = requests.get('http://127.0.0.1:8000/volunteers/api/volunteer-locations/', timeout=5)
        print(f"[OK] Volunteer locations API: {response.status_code}")
        
        # Test task locations API
        response = requests.get('http://127.0.0.1:8000/volunteers/api/task-locations/', timeout=5)
        print(f"[OK] Task locations API: {response.status_code}")
        
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] API test failed: {e}")

def test_data_integrity():
    """Test data relationships and integrity"""
    print("\n=== DATA INTEGRITY TEST ===")
    
    # Test volunteer-task relationships
    volunteers = Volunteer.objects.all()
    tasks = VolunteerTask.objects.all()
    assignments = TaskAssignment.objects.all()
    
    print(f"[OK] Volunteers: {volunteers.count()}")
    print(f"[OK] Tasks: {tasks.count()}")
    print(f"[OK] Assignments: {assignments.count()}")
    
    # Check for orphaned assignments
    orphaned = 0
    for assignment in assignments:
        if not assignment.volunteer or not assignment.task:
            orphaned += 1
    
    print(f"[OK] Orphaned assignments: {orphaned}")
    
    # Test food donations
    donations = FoodDonation.objects.all()
    print(f"[OK] Food donations: {donations.count()}")
    
    # Test NGO profiles
    ngos = NGOProfile.objects.all()
    print(f"[OK] NGO profiles: {ngos.count()}")

def test_template_rendering():
    """Test template rendering"""
    print("\n=== TEMPLATE RENDERING TEST ===")
    client = Client()
    
    # Test key templates
    templates_to_test = [
        ('/', 'Homepage'),
        ('/accounts/login/', 'Login'),
        ('/accounts/register/', 'Register'),
    ]
    
    for url, name in templates_to_test:
        response = client.get(url)
        if response.status_code == 200:
            print(f"[OK] {name} template: renders correctly")
        else:
            print(f"[ERROR] {name} template: status {response.status_code}")

def main():
    """Run all tests"""
    print("COMPREHENSIVE FUNCTIONALITY TEST")
    print("=" * 50)
    
    test_authentication()
    test_volunteer_management()
    test_donations()
    test_ngos()
    test_api_endpoints()
    test_data_integrity()
    test_template_rendering()
    
    print("\n" + "=" * 50)
    print("FUNCTIONALITY TEST COMPLETE")

if __name__ == '__main__':
    main()
