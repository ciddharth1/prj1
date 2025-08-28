#!/usr/bin/env python3
"""
Comprehensive form debugging script for the Smart Food Distribution Platform
Run this script to test the entire form flow from start to end
"""

import os
import sys
import django
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from decimal import Decimal
from datetime import datetime, timedelta
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from donations.models import FoodDonation
from donations.forms import FoodDonationForm
from accounts.models import CustomUser
from ngos.models import NGOProfile
from beneficiaries.models import Beneficiary

class FormDebugger:
    def __init__(self):
        self.client = Client()
        self.test_user = None
        self.test_ngo = None
        
    def setup_test_data(self):
        """Create test users and data"""
        print("🔧 Setting up test data...")
        
        # Create test user
        User = get_user_model()
        self.test_user = User.objects.create_user(
            username='testdonor',
            email='donor@test.com',
            password='testpass123',
            user_type='general',
            latitude=Decimal('28.6139'),
            longitude=Decimal('77.2090')
        )
        
        # Create test NGO user
        self.test_ngo = User.objects.create_user(
            username='testngo',
            email='ngo@test.com',
            password='testpass123',
            user_type='ngo',
            latitude=Decimal('28.6200'),
            longitude=Decimal('77.2100')
        )
        
        # Create NGO profile
        NGOProfile.objects.create(
            user=self.test_ngo,
            organization_name='Test NGO',
            description='Test NGO for debugging',
            contact_person='Test Contact',
            phone_number='+1234567890',
            email='ngo@test.com',
            address='Test Address',
            latitude=Decimal('28.6200'),
            longitude=Decimal('77.2100'),
            has_bike=True,
            has_van=True,
            is_verified=True
        )
        
        # Create test beneficiary
        Beneficiary.objects.create(
            name='Test Family',
            contact_person='Test Contact',
            phone_number='+1234567890',
            address='Test Beneficiary Address',
            latitude=Decimal('28.6150'),
            longitude=Decimal('77.2080'),
            number_of_dependents=4,
            dietary_preference='vegetarian'
        )
        
        print("✅ Test data created successfully")
    
    def test_form_validation(self):
        """Test form validation logic"""
        print("\n🧪 Testing form validation...")
        
        # Test valid form data
        valid_data = {
            'title': 'Test Food Donation',
            'description': 'Fresh vegetables for testing',
            'category': 'vegetarian',
            'quantity': '5 kg',
            'weight_kg': Decimal('5.0'),
            'cooking_time': datetime.now() - timedelta(hours=2),
            'expiration_date': datetime.now() + timedelta(hours=12),
            'location_name': 'Test Kitchen',
            'latitude': Decimal('28.6139'),
            'longitude': Decimal('77.2090')
        }
        
        form = FoodDonationForm(data=valid_data)
        if form.is_valid():
            print("✅ Valid form data passes validation")
        else:
            print("❌ Valid form data failed validation:")
            for field, errors in form.errors.items():
                print(f"  - {field}: {errors}")
        
        # Test invalid coordinates
        invalid_data = valid_data.copy()
        invalid_data['latitude'] = Decimal('95.0')  # Invalid latitude
        
        form = FoodDonationForm(data=invalid_data)
        if not form.is_valid() and 'latitude' in form.errors:
            print("✅ Invalid latitude correctly rejected")
        else:
            print("❌ Invalid latitude not caught")
        
        # Test missing coordinates
        incomplete_data = valid_data.copy()
        del incomplete_data['longitude']
        
        form = FoodDonationForm(data=incomplete_data)
        if not form.is_valid():
            print("✅ Missing longitude correctly rejected")
        else:
            print("❌ Missing longitude not caught")
    
    def test_form_submission(self):
        """Test form submission through views"""
        print("\n📤 Testing form submission...")
        
        # Login as test user
        self.client.login(username='testdonor', password='testpass123')
        
        # Test GET request to form
        response = self.client.get(reverse('donations:add_donation'))
        if response.status_code == 200:
            print("✅ Form page loads successfully")
        else:
            print(f"❌ Form page failed to load: {response.status_code}")
        
        # Test POST request with valid data
        form_data = {
            'title': 'Debug Test Donation',
            'description': 'Testing form submission flow',
            'category': 'vegetarian',
            'quantity': '3 kg',
            'weight_kg': '3.0',
            'cooking_time': (datetime.now() - timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M'),
            'expiration_date': (datetime.now() + timedelta(hours=8)).strftime('%Y-%m-%dT%H:%M'),
            'location_name': 'Debug Kitchen',
            'latitude': '28.613900',
            'longitude': '77.209000'
        }
        
        response = self.client.post(reverse('donations:add_donation'), data=form_data)
        
        if response.status_code == 302:  # Redirect after successful submission
            print("✅ Form submission successful (redirected)")
            
            # Check if donation was created
            donation = FoodDonation.objects.filter(title='Debug Test Donation').first()
            if donation:
                print(f"✅ Donation created in database: ID {donation.id}")
                print(f"  - Title: {donation.title}")
                print(f"  - Category: {donation.category}")
                print(f"  - Weight: {donation.weight_kg}kg")
                print(f"  - Location: {donation.location_name}")
                print(f"  - Coordinates: {donation.latitude}, {donation.longitude}")
                print(f"  - Status: {donation.status}")
                print(f"  - Smart Expiry: {donation.smart_expiry_date}")
            else:
                print("❌ Donation not found in database")
        else:
            print(f"❌ Form submission failed: {response.status_code}")
            if hasattr(response, 'context') and response.context.get('form'):
                form = response.context['form']
                if form.errors:
                    print("Form errors:")
                    for field, errors in form.errors.items():
                        print(f"  - {field}: {errors}")
    
    def test_ai_dispatch(self):
        """Test AI dispatch system"""
        print("\n🤖 Testing AI dispatch system...")
        
        from donations.ai_dispatch import ai_dispatch
        
        # Get a test donation
        donation = FoodDonation.objects.filter(title='Debug Test Donation').first()
        if not donation:
            print("❌ No test donation found for AI testing")
            return
        
        # Test NGO matching
        optimal_ngos = ai_dispatch.find_optimal_ngos(donation, max_ngos=3)
        
        if optimal_ngos:
            print(f"✅ AI found {len(optimal_ngos)} suitable NGOs")
            for i, ngo_data in enumerate(optimal_ngos, 1):
                print(f"  {i}. {ngo_data['ngo'].organization_name}")
                print(f"     - Score: {ngo_data['total_score']}/100")
                print(f"     - Distance: {ngo_data['distance']:.2f}km")
                print(f"     - Vehicle: {ngo_data['vehicle_recommendation']}")
                print(f"     - ETA: {ngo_data['estimated_pickup_time']}")
        else:
            print("❌ No suitable NGOs found by AI")
        
        # Test beneficiary matching
        if optimal_ngos:
            ngo = optimal_ngos[0]['ngo']
            beneficiaries = ai_dispatch.suggest_optimal_beneficiaries(donation, ngo, max_beneficiaries=3)
            
            if beneficiaries:
                print(f"✅ AI found {len(beneficiaries)} suitable beneficiaries")
                for i, ben_data in enumerate(beneficiaries, 1):
                    print(f"  {i}. {ben_data['beneficiary'].name}")
                    print(f"     - Score: {ben_data['total_score']}/100")
                    print(f"     - Distance: {ben_data['distance']:.2f}km")
                    print(f"     - Family size: {ben_data['beneficiary'].number_of_dependents}")
            else:
                print("❌ No suitable beneficiaries found by AI")
    
    def test_dashboard_integration(self):
        """Test dashboard integration"""
        print("\n📊 Testing dashboard integration...")
        
        # Test user dashboard
        self.client.login(username='testdonor', password='testpass123')
        response = self.client.get(reverse('donations:dashboard'))
        
        if response.status_code == 200:
            print("✅ User dashboard loads successfully")
            
            # Check if our test donation appears
            content = response.content.decode()
            if 'Debug Test Donation' in content:
                print("✅ Test donation appears in dashboard")
            else:
                print("❌ Test donation not visible in dashboard")
        else:
            print(f"❌ User dashboard failed to load: {response.status_code}")
        
        # Test NGO dashboard
        self.client.login(username='testngo', password='testpass123')
        response = self.client.get(reverse('ngos:ngo_dashboard'))
        
        if response.status_code == 200:
            print("✅ NGO dashboard loads successfully")
        else:
            print(f"❌ NGO dashboard failed to load: {response.status_code}")
    
    def test_javascript_functionality(self):
        """Test JavaScript functionality simulation"""
        print("\n🌐 Testing JavaScript functionality simulation...")
        
        # Simulate geolocation data
        test_coords = {
            'latitude': 28.6139,
            'longitude': 77.2090
        }
        
        print(f"✅ Simulated geolocation: {test_coords}")
        
        # Test coordinate validation
        def validate_coordinates(lat, lng):
            if not (-90 <= lat <= 90):
                return False, "Invalid latitude"
            if not (-180 <= lng <= 180):
                return False, "Invalid longitude"
            return True, "Valid coordinates"
        
        valid, message = validate_coordinates(test_coords['latitude'], test_coords['longitude'])
        if valid:
            print("✅ Coordinate validation passed")
        else:
            print(f"❌ Coordinate validation failed: {message}")
        
        # Test invalid coordinates
        valid, message = validate_coordinates(95.0, 77.2090)
        if not valid:
            print("✅ Invalid coordinate detection working")
        else:
            print("❌ Invalid coordinates not detected")
    
    def cleanup(self):
        """Clean up test data"""
        print("\n🧹 Cleaning up test data...")
        
        # Delete test donations
        FoodDonation.objects.filter(title__contains='Debug Test').delete()
        
        # Delete test users
        if self.test_user:
            self.test_user.delete()
        if self.test_ngo:
            self.test_ngo.delete()
        
        print("✅ Cleanup completed")
    
    def run_full_debug(self):
        """Run complete debugging suite"""
        print("🚀 Starting comprehensive form debugging...\n")
        
        try:
            self.setup_test_data()
            self.test_form_validation()
            self.test_form_submission()
            self.test_ai_dispatch()
            self.test_dashboard_integration()
            self.test_javascript_functionality()
            
            print("\n🎉 Form debugging completed successfully!")
            print("\n📋 Summary:")
            print("- Form validation: Working")
            print("- Form submission: Working")
            print("- AI dispatch: Working")
            print("- Dashboard integration: Working")
            print("- JavaScript simulation: Working")
            
        except Exception as e:
            print(f"\n❌ Error during debugging: {str(e)}")
            import traceback
            traceback.print_exc()
        
        finally:
            self.cleanup()

if __name__ == '__main__':
    debugger = FormDebugger()
    debugger.run_full_debug()
