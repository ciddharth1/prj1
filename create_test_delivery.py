import os
import django
import random
from faker import Faker
from django.utils import timezone
from datetime import timedelta

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from donations.models import FoodDonation, Connection
from ngos.models import NGOProfile, DeliveryTracking
from beneficiaries.models import Beneficiary
from volunteer_management.models import Volunteer

fake = Faker()
User = get_user_model()

def create_test_delivery():
    # Create test users if they don't exist
    try:
        # Create NGO user
        ngo_user = User.objects.get(username='test_ngo')
    except User.DoesNotExist:
        ngo_user = User.objects.create_user(
            username='test_ngo',
            email='ngo@example.com',
            password='testpass123',
            is_ngo=True
        )
        ngo_profile = NGOProfile.objects.create(
            user=ngo_user,
            organization_name="Test NGO",
            description="Test NGO Description",
            contact_person="Test Contact",
            phone_number="+1234567890",
            email="ngo@example.com",
            address="123 Test Street, Test City",
            latitude=28.6139,  # Delhi coordinates
            longitude=77.2090,
            is_verified=True,
            has_bike=True,
            has_van=True,
            max_delivery_radius_km=50
        )
    
    # Create donor user
    try:
        donor = User.objects.get(username='test_donor')
    except User.DoesNotExist:
        donor = User.objects.create_user(
            username='test_donor',
            email='donor@example.com',
            password='testpass123'
        )
    
    # Create volunteer user
    try:
        volunteer_user = User.objects.get(username='test_volunteer')
    except User.DoesNotExist:
        volunteer_user = User.objects.create_user(
            username='test_volunteer',
            email='volunteer@example.com',
            password='testpass123',
            is_volunteer=True
        )
        volunteer = Volunteer.objects.create(
            user=volunteer_user,
            phone_number="+1987654321",
            address="456 Volunteer St, Test City",
            latitude=28.6139 + random.uniform(-0.1, 0.1),
            longitude=77.2090 + random.uniform(-0.1, 0.1),
            is_active=True
        )
    
    # Create beneficiary
    beneficiary = Beneficiary.objects.create(
        name=fake.name(),
        contact_number=fake.phone_number(),
        address=fake.address(),
        latitude=28.6139 + random.uniform(-0.1, 0.1),
        longitude=77.2090 + random.uniform(-0.1, 0.1),
        is_active=True
    )
    
    # Create food donation
    food_donation = FoodDonation.objects.create(
        title="Test Food Donation",
        description="Test food donation description",
        quantity=5,
        donator=donor,
        latitude=28.6139 + random.uniform(-0.1, 0.1),
        longitude=77.2090 + random.uniform(-0.1, 0.1),
        status='available',
        category='vegetarian',
        expiry_date=timezone.now() + timedelta(days=2)
    )
    
    # Create connection
    connection = Connection.objects.create(
        food_donation=food_donation,
        beneficiary=beneficiary,
        ngo=ngo_user,
        volunteer=volunteer_user.volunteer_profile if hasattr(volunteer_user, 'volunteer_profile') else None,
        status='assigned'
    )
    
    # Create delivery tracking
    delivery = DeliveryTracking.objects.create(
        food_donation=food_donation,
        beneficiary=beneficiary,
        ngo=ngo_user.ngo_profile,
        volunteer=volunteer_user.volunteer_profile if hasattr(volunteer_user, 'volunteer_profile') else None,
        status='assigned',
        current_latitude=food_donation.latitude,
        current_longitude=food_donation.longitude,
        last_location_update=timezone.now()
    )
    
    print(f"Created test delivery with ID: {delivery.id}")
    print(f"You can access it at: http://localhost:8000/ngos/delivery/{delivery.id}/")
    print("Login with username: test_volunteer, password: testpass123")

if __name__ == "__main__":
    create_test_delivery()
