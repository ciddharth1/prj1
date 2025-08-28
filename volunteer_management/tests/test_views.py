from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from volunteer_management.models import Volunteer
import json

User = get_user_model()

class VolunteerProfileViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        self.volunteer = Volunteer.objects.create(
            user=self.user,
            phone_number='+1234567890',
            address='123 Test St',
            latitude=12.9716,
            longitude=77.5946,
            max_distance_km=25.0,
            skills=['driver', 'packer'],
            availability=['weekday_morning', 'weekend_afternoon']
        )
        self.url = reverse('volunteer_management:volunteer_profile')

    def test_volunteer_profile_GET_authenticated(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'volunteer_management/volunteer_profile.html')
        self.assertContains(response, 'Volunteer Profile')
        # Check if the form contains the initial data
        form = response.context['form']
        self.assertEqual(form.initial.get('phone_number'), '+1234567890')
        self.assertEqual(form.initial.get('address'), '123 Test St')

    def test_volunteer_profile_GET_unauthenticated(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)  # Should redirect to login

    def test_volunteer_profile_POST_valid_data(self):
        self.client.login(username='testuser', password='testpass123')
        data = {
            'phone_number': '+1987654321',
            'address': '456 New St, Test City',
            'latitude': '13.0827',
            'longitude': '80.2707',
            'max_distance_km': '30.0',
            'skills': ['driver', 'deliverer'],  # Send as list, not JSON string
            'availability': ['weekday_afternoon', 'weekend_morning'],  # Send as list
        }
        response = self.client.post(self.url, data, follow=True)
        
        # Check if the response is a redirect (success)
        self.assertEqual(response.status_code, 200)
        
        # Refresh the volunteer object from the database
        volunteer = Volunteer.objects.get(user=self.user)
        
        # Check if the data was saved correctly
        self.assertEqual(volunteer.phone_number, '+1987654321')
        self.assertEqual(volunteer.address, '456 New St, Test City')
        self.assertEqual(float(volunteer.latitude), 13.0827)
        self.assertEqual(float(volunteer.longitude), 80.2707)
        self.assertEqual(float(volunteer.max_distance_km), 30.0)
        self.assertCountEqual(volunteer.skills, ['driver', 'deliverer'])
        self.assertCountEqual(volunteer.availability, ['weekday_afternoon', 'weekend_morning'])
        
        # Check for success message
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "Volunteer profile updated successfully!")

    def test_volunteer_profile_POST_invalid_data(self):
        self.client.login(username='testuser', password='testpass123')
        
        # Test 1: Missing required fields and invalid coordinates
        data = {
            'phone_number': '',  # Invalid: required field
            'address': '',  # Invalid: required field
            'latitude': 'invalid',  # Invalid: not a number
            'longitude': '77.5946',
            'max_distance_km': '25.0',
            'skills': ['driver'],  # Valid skill
            'availability': ['weekday_morning'],  # Valid availability
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)  # Should re-render form with errors
        
        # Check if form has errors
        form = response.context['form']
        self.assertFalse(form.is_valid())
        
        # Check specific field errors
        self.assertIn('phone_number', form.errors)
        self.assertIn('This field is required.', form.errors['phone_number'])
        
        self.assertIn('address', form.errors)
        self.assertIn('This field is required.', form.errors['address'])
        
        self.assertIn('latitude', form.errors)
        
        # Check if the form still contains the submitted (invalid) data
        self.assertEqual(form.data.get('phone_number'), '')
        self.assertEqual(form.data.get('address'), '')
        self.assertEqual(form.data.get('latitude'), 'invalid')
        self.assertEqual(form.data.get('longitude'), '77.5946')
        
        # Test 2: Invalid max_distance_km
        data = {
            'phone_number': '+1234567890',
            'address': '123 Test St',
            'latitude': '12.9716',
            'longitude': '77.5946',
            'max_distance_km': '0',  # Invalid: must be positive
            'skills': ['driver'],
            'availability': ['weekday_morning'],
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        self.assertFalse(form.is_valid())
        self.assertIn('max_distance_km', form.errors)
        
        # Test 3: Invalid skills and availability
        data = {
            'phone_number': '+1234567890',
            'address': '123 Test St',
            'latitude': '12.9716',
            'longitude': '77.5946',
            'max_distance_km': '25.0',
            'skills': ['invalid_skill'],  # Invalid: not a valid choice
            'availability': ['invalid_availability'],  # Invalid: not a valid choice
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        self.assertFalse(form.is_valid())
        self.assertIn('skills', form.errors)
        self.assertIn('availability', form.errors)
