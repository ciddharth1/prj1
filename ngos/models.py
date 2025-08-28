from django.db import models
from django.conf import settings
from django.utils import timezone

# Create your models here.

class NGOProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ngo_profile')
    organization_name = models.CharField(max_length=200)
    description = models.TextField()
    contact_person = models.CharField(max_length=200)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    website = models.URLField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    # Vehicle information for AI dispatch
    has_bike = models.BooleanField(default=True, help_text="Has bike for deliveries ≤10kg")
    has_van = models.BooleanField(default=False, help_text="Has van for deliveries >10kg")
    max_delivery_radius_km = models.PositiveIntegerField(default=25, help_text="Maximum delivery radius in km")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.organization_name
    
    class Meta:
        verbose_name = "NGO Profile"
        verbose_name_plural = "NGO Profiles"

class DeliveryTracking(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('assigned', 'Assigned'),
        ('picked_up', 'Picked Up'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    food_donation = models.ForeignKey('donations.FoodDonation', on_delete=models.CASCADE)
    beneficiary = models.ForeignKey('beneficiaries.Beneficiary', on_delete=models.CASCADE, null=True, blank=True)
    volunteer = models.ForeignKey('volunteer_management.Volunteer', on_delete=models.SET_NULL, null=True, blank=True)
    ngo = models.ForeignKey(NGOProfile, on_delete=models.CASCADE)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    current_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    assigned_at = models.DateTimeField(auto_now_add=True)
    picked_up_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    last_location_update = models.DateTimeField(null=True, blank=True)
    
    # OTP verification for pickup
    otp_code = models.CharField(max_length=6, blank=True)
    otp_expires_at = models.DateTimeField(null=True, blank=True)
    otp_verified_at = models.DateTimeField(null=True, blank=True)
    
    estimated_delivery_time = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    
    def __str__(self):
        ben = getattr(self.beneficiary, 'name', 'Unassigned')
        return f"{self.food_donation.title} -> {ben}"
    
    @property
    def is_active(self):
        return self.status in ['assigned', 'picked_up', 'in_transit']
    
    def update_location(self, latitude, longitude):
        self.current_latitude = latitude
        self.current_longitude = longitude
        self.last_location_update = timezone.now()
        self.save()
