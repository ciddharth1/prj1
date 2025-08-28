import os
import django
from django.utils import timezone

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from donations.models import FoodDonation
from beneficiaries.models import Beneficiary
from ngos.models import NGOProfile, DeliveryTracking

User = get_user_model()

def create_simple_delivery():
    # Get or create a test user (superuser)
    admin_user = User.objects.filter(is_superuser=True).first()
    if not admin_user:
        print("No admin user found. Please create a superuser first.")
        return
    
    # Create or get NGO profile
    ngo_profile, _ = NGOProfile.objects.get_or_create(
        user=admin_user,
        defaults={
            'organization_name': 'Test NGO',
            'description': 'Test NGO for delivery tracking',
            'contact_person': 'Test Contact',
            'phone_number': '+1234567890',
            'email': 'test@example.com',
            'address': '123 Test St, Test City',
            'latitude': 28.6139,  # Delhi coordinates
            'longitude': 77.2090,
            'is_verified': True,
            'has_bike': True,
            'has_van': True,
            'max_delivery_radius_km': 50
        }
    )
    
    # Create a test food donation
    food_donation = FoodDonation.objects.create(
        title='Test Food Donation',
        description='Test food for delivery tracking',
        quantity='5 kg',
        weight_kg=5.0,
        donor=admin_user,
        latitude=28.6139 + 0.01,  # Slightly offset from NGO
        longitude=77.2090 + 0.01,
        status='available',
        category='vegetarian',
        food_type='rice',
        storage_temperature='refrigerated',
        packaging_condition='sealed',
        location_name='Test Location',
        cooking_time=timezone.now() - timezone.timedelta(hours=1),
        expiration_date=timezone.now() + timezone.timedelta(hours=23)
    )
    
    # Create a test beneficiary
    beneficiary = Beneficiary.objects.create(
        name='Test Beneficiary',
        contact_person='Test Contact',
        phone_number='+1987654321',
        address='456 Delivery St, Test City',
        latitude=28.6139 - 0.02,  # Different location
        longitude=77.2090 - 0.02,
        number_of_dependents=2,
        dietary_preference='no_preference',
        is_active=True
    )
    
    # Create delivery tracking
    delivery = DeliveryTracking.objects.create(
        food_donation=food_donation,
        beneficiary=beneficiary,
        ngo=ngo_profile,
        status='assigned',
        current_latitude=food_donation.latitude,
        current_longitude=food_donation.longitude,
        last_location_update=timezone.now()
    )
    
    print(f"\nTest delivery created successfully!")
    print(f"Delivery ID: {delivery.id}")
    print(f"Access URL: http://localhost:8000/ngos/delivery/{delivery.id}/")
    print("\nLogin with your admin credentials to view the delivery tracking.")

if __name__ == "__main__":
    create_simple_delivery()
