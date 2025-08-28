#!/usr/bin/env python
"""
Comprehensive end-to-end debugging of the entire Django system
"""
import os
import django
import traceback

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.core.management import call_command
from donations.models import FoodDonation
from donations.forms import FoodDonationForm
from beneficiaries.models import Beneficiary
from ngos.models import NGOProfile
from volunteer_management.models import Volunteer, VolunteerTask

User = get_user_model()

class ComprehensiveDebugger:
    def __init__(self):
        self.client = Client()
        self.errors = []
        self.warnings = []
        self.success_count = 0
        
    def log_error(self, test_name, error):
        self.errors.append(f"[ERROR] {test_name}: {error}")
        print(f"[ERROR] {test_name}: {error}")
        
    def log_warning(self, test_name, warning):
        self.warnings.append(f"[WARN] {test_name}: {warning}")
        print(f"[WARN] {test_name}: {warning}")
        
    def log_success(self, test_name):
        self.success_count += 1
        print(f"[OK] {test_name}")
        
    def test_system_checks(self):
        """Test Django system checks"""
        print("\n=== SYSTEM CHECKS ===")
        try:
            call_command('check', verbosity=0)
            self.log_success("Django system check")
        except Exception as e:
            self.log_error("Django system check", str(e))
            
    def test_database_integrity(self):
        """Test database models and relationships"""
        print("\n=== DATABASE INTEGRITY ===")
        
        # Test model counts
        try:
            user_count = User.objects.count()
            donation_count = FoodDonation.objects.count()
            beneficiary_count = Beneficiary.objects.count()
            ngo_count = NGOProfile.objects.count()
            volunteer_count = Volunteer.objects.count()
            task_count = VolunteerTask.objects.count()
            
            print(f"   Users: {user_count}")
            print(f"   Donations: {donation_count}")
            print(f"   Beneficiaries: {beneficiary_count}")
            print(f"   NGOs: {ngo_count}")
            print(f"   Volunteers: {volunteer_count}")
            print(f"   Tasks: {task_count}")
            
            self.log_success("Database model counts")
            
        except Exception as e:
            self.log_error("Database model counts", str(e))
            
        # Test AI prediction fields
        try:
            donations_with_ai = FoodDonation.objects.exclude(ai_predicted_spoilage__isnull=True).count()
            print(f"   Donations with AI predictions: {donations_with_ai}/{donation_count}")
            
            if donations_with_ai < donation_count:
                self.log_warning("AI predictions", f"{donation_count - donations_with_ai} donations missing AI predictions")
            else:
                self.log_success("AI predictions complete")
                
        except Exception as e:
            self.log_error("AI prediction check", str(e))
            
    def test_authentication_flow(self):
        """Test user authentication"""
        print("\n=== AUTHENTICATION FLOW ===")
        
        # Test login page
        try:
            response = self.client.get('/accounts/login/')
            if response.status_code == 200:
                self.log_success("Login page accessible")
            else:
                self.log_error("Login page", f"Status {response.status_code}")
        except Exception as e:
            self.log_error("Login page", str(e))
            
        # Test admin login
        try:
            login_success = self.client.login(username='admin', password='admin123')
            if login_success:
                self.log_success("Admin login")
            else:
                self.log_error("Admin login", "Login failed")
        except Exception as e:
            self.log_error("Admin login", str(e))
            
    def test_donation_system(self):
        """Test donation system end-to-end"""
        print("\n=== DONATION SYSTEM ===")
        
        # Test dashboard access
        try:
            response = self.client.get('/donations/')
            if response.status_code == 200:
                self.log_success("Donations dashboard")
                
                # Check for AI timer elements
                content = response.content.decode()
                if 'spoilage-timer' in content:
                    self.log_success("AI timer elements present")
                else:
                    self.log_warning("AI timer elements", "Not found in dashboard")
                    
                if 'SpoilageTimer' in content:
                    self.log_success("JavaScript timer class")
                else:
                    self.log_warning("JavaScript timer", "SpoilageTimer class not found")
                    
            else:
                self.log_error("Donations dashboard", f"Status {response.status_code}")
        except Exception as e:
            self.log_error("Donations dashboard", str(e))
            
        # Test add donation page
        try:
            response = self.client.get('/donations/add/')
            if response.status_code == 200:
                self.log_success("Add donation page")
                
                # Check for new AI fields
                content = response.content.decode()
                ai_fields = ['food_type', 'food_subtype', 'storage_temperature', 'packaging_condition']
                missing_fields = []
                
                for field in ai_fields:
                    if field not in content:
                        missing_fields.append(field)
                        
                if missing_fields:
                    self.log_warning("Add donation form", f"Missing AI fields: {missing_fields}")
                else:
                    self.log_success("Add donation form has all AI fields")
                    
            else:
                self.log_error("Add donation page", f"Status {response.status_code}")
        except Exception as e:
            self.log_error("Add donation page", str(e))
            
        # Test donation form validation
        try:
            form_data = {
                'title': 'Test Donation Debug',
                'description': 'Testing form validation',
                'category': 'vegetarian',
                'food_type': 'fruits',
                'food_subtype': 'apple',
                'quantity': '5 kg',
                'weight_kg': 2.5,
                'cooking_time': '2025-08-23T10:00',
                'expiration_date': '2025-08-24T10:00',
                'storage_temperature': 'refrigerated',
                'packaging_condition': 'sealed',
                'location_name': 'Test Kitchen',
                'latitude': 28.6139,
                'longitude': 77.2090
            }
            
            form = FoodDonationForm(data=form_data)
            if form.is_valid():
                self.log_success("Donation form validation")
            else:
                self.log_error("Donation form validation", f"Errors: {form.errors}")
                
        except Exception as e:
            self.log_error("Donation form validation", str(e))
            
    def test_volunteer_system(self):
        """Test volunteer management system"""
        print("\n=== VOLUNTEER SYSTEM ===")
        
        try:
            response = self.client.get('/volunteers/dashboard/')
            if response.status_code in [200, 302]:  # 302 for redirect is OK
                self.log_success("Volunteer dashboard")
            else:
                self.log_error("Volunteer dashboard", f"Status {response.status_code}")
        except Exception as e:
            self.log_error("Volunteer dashboard", str(e))
            
        try:
            response = self.client.get('/volunteers/task-management/')
            if response.status_code == 200:
                self.log_success("Task management page")
            else:
                self.log_error("Task management page", f"Status {response.status_code}")
        except Exception as e:
            self.log_error("Task management page", str(e))
            
    def test_ngo_system(self):
        """Test NGO system"""
        print("\n=== NGO SYSTEM ===")
        
        try:
            response = self.client.get('/ngos/')
            if response.status_code in [200, 302]:
                self.log_success("NGO dashboard")
            else:
                self.log_error("NGO dashboard", f"Status {response.status_code}")
        except Exception as e:
            self.log_error("NGO dashboard", str(e))
            
    def test_api_endpoints(self):
        """Test API endpoints"""
        print("\n=== API ENDPOINTS ===")
        
        endpoints = [
            '/volunteers/api/volunteer-locations/',
            '/volunteers/api/task-locations/'
        ]
        
        for endpoint in endpoints:
            try:
                response = self.client.get(endpoint)
                if response.status_code == 200:
                    self.log_success(f"API {endpoint}")
                else:
                    self.log_warning(f"API {endpoint}", f"Status {response.status_code}")
            except Exception as e:
                self.log_error(f"API {endpoint}", str(e))
                
    def test_ai_spoilage_system(self):
        """Test AI spoilage prediction system"""
        print("\n=== AI SPOILAGE SYSTEM ===")
        
        try:
            from donations.ai_spoilage_predictor import spoilage_predictor
            from datetime import datetime
            
            # Test predictor directly
            prediction = spoilage_predictor.predict_spoilage_time(
                food_type='fruits',
                food_subtype='apple',
                temperature='refrigerated',
                packaging='sealed',
                weight_kg=1.0,
                upload_time=datetime.now()
            )
            
            required_keys = ['spoilage_time', 'hours_remaining', 'urgency_level', 'urgency_color']
            missing_keys = [key for key in required_keys if key not in prediction]
            
            if missing_keys:
                self.log_error("AI predictor", f"Missing keys: {missing_keys}")
            else:
                self.log_success("AI predictor functionality")
                
        except Exception as e:
            self.log_error("AI predictor", str(e))
            
        # Test donation model methods
        try:
            donation = FoodDonation.objects.filter(status='available').first()
            if donation:
                countdown_data = donation.expiry_countdown_data
                if 'urgency_level' in countdown_data:
                    self.log_success("Donation countdown data")
                else:
                    self.log_error("Donation countdown data", "Missing urgency_level")
            else:
                self.log_warning("Donation countdown test", "No available donations")
                
        except Exception as e:
            self.log_error("Donation countdown data", str(e))
            
    def test_template_rendering(self):
        """Test template rendering"""
        print("\n=== TEMPLATE RENDERING ===")
        
        templates_to_test = [
            ('/', 'Homepage'),
            ('/accounts/register/', 'Registration'),
            ('/beneficiaries/', 'Beneficiaries'),
        ]
        
        for url, name in templates_to_test:
            try:
                response = self.client.get(url)
                if response.status_code in [200, 302]:
                    self.log_success(f"{name} template")
                else:
                    self.log_warning(f"{name} template", f"Status {response.status_code}")
            except Exception as e:
                self.log_error(f"{name} template", str(e))
                
    def run_comprehensive_debug(self):
        """Run all debug tests"""
        print("COMPREHENSIVE END-TO-END DEBUGGING")
        print("=" * 60)
        
        self.test_system_checks()
        self.test_database_integrity()
        self.test_authentication_flow()
        self.test_donation_system()
        self.test_volunteer_system()
        self.test_ngo_system()
        self.test_api_endpoints()
        self.test_ai_spoilage_system()
        self.test_template_rendering()
        
        # Summary
        print("\n" + "=" * 60)
        print("DEBUG SUMMARY")
        print("=" * 60)
        print(f"✅ Successful tests: {self.success_count}")
        print(f"⚠️  Warnings: {len(self.warnings)}")
        print(f"❌ Errors: {len(self.errors)}")
        
        if self.warnings:
            print("\nWARNINGS:")
            for warning in self.warnings:
                print(f"  {warning}")
                
        if self.errors:
            print("\nERRORS:")
            for error in self.errors:
                print(f"  {error}")
        else:
            print("\n🎉 NO CRITICAL ERRORS FOUND!")
            
        print("\n" + "=" * 60)

if __name__ == '__main__':
    debugger = ComprehensiveDebugger()
    debugger.run_comprehensive_debug()
