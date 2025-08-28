from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta, datetime
import math

class FoodDonation(models.Model):
    FOOD_CATEGORY_CHOICES = [
        ('vegetarian', 'Vegetarian'),
        ('non_vegetarian', 'Non-Vegetarian'),
    ]
    
    FOOD_TYPE_CHOICES = [
        # Indian Breads
        ('chapati', 'Chapati/Roti'),
        ('naan', 'Naan'),
        ('paratha', 'Paratha'),
        ('puri', 'Puri'),
        
        # Rice Items
        ('rice', 'Plain Rice'),
        ('biryani', 'Biryani'),
        ('pulao', 'Pulao'),
        ('fried_rice', 'Fried Rice'),
        
        # Vegetables (Sabji)
        ('sabji_dry', 'Dry Sabji'),
        ('sabji_gravy', 'Gravy Sabji'),
        ('mixed_veg', 'Mixed Vegetables'),
        
        # Lentils (Dal)
        ('dal', 'Dal'),
        ('sambar', 'Sambar'),
        ('rasam', 'Rasam'),
        
        # Sweets
        ('sweet_milk', 'Milk-based Sweets (Rasgulla, Gulab Jamun)'),
        ('sweet_dry', 'Dry Sweets (Laddu, Barfi)'),
        ('halwa', 'Halwa'),
        
        # Snacks
        ('samosa', 'Samosa'),
        ('pakora', 'Pakora'),
        ('chaat', 'Chaat Items'),
        
        # Non-Vegetarian
        ('chicken_curry', 'Chicken Curry'),
        ('mutton_curry', 'Mutton Curry'),
        ('fish_curry', 'Fish Curry'),
        ('egg_curry', 'Egg Curry'),
        
        # Dry/Packaged Items
        ('dry_fruits', 'Dry Fruits'),
        ('biscuits', 'Biscuits'),
        ('packaged_food', 'Packaged Food'),
        ('canned_food', 'Canned Food'),
        
        # Others
        ('soup', 'Soup'),
        ('salad', 'Salad'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('connected', 'Connected'),
        ('delivered', 'Delivered'),
        ('expired', 'Expired'),
    ]
    
    donor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='donations')
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=15, choices=FOOD_CATEGORY_CHOICES)
    quantity = models.CharField(max_length=100)  # e.g., "5 kg", "10 pieces"
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2, default=1.0, null=False, blank=False, help_text="Weight in kilograms")
    cooking_time = models.DateTimeField(help_text="When the food was cooked")
    expiration_date = models.DateTimeField()
    smart_expiry_date = models.DateTimeField(blank=True, null=True, help_text="AI-calculated expiry based on weather")
    
    # New fields for AI spoilage prediction
    food_type = models.CharField(max_length=50, choices=FOOD_TYPE_CHOICES, default='other', help_text="Specific food type")
    food_subtype = models.CharField(max_length=50, blank=True, null=True, help_text="Additional food details")
    storage_temperature = models.CharField(max_length=20, default='refrigerated', 
                                         choices=[
                                             ('refrigerated', 'Refrigerated'),
                                             ('room_temperature', 'Room Temperature'),
                                             ('hot', 'Hot'),
                                             ('frozen', 'Frozen')
                                         ])
    packaging_condition = models.CharField(max_length=20, default='sealed',
                                         choices=[
                                             ('sealed', 'Sealed'),
                                             ('vacuum_packed', 'Vacuum Packed'),
                                             ('open', 'Open'),
                                             ('damaged', 'Damaged')
                                         ])
    ai_predicted_spoilage = models.DateTimeField(blank=True, null=True, help_text="AI-predicted spoilage time")
    spoilage_urgency_level = models.CharField(max_length=20, blank=True, null=True)
    location_name = models.CharField(max_length=200)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    image = models.ImageField(upload_to='donations/', blank=True, null=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='available')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} by {self.donor.username}"
    
    @property
    def is_expired(self):
        # AI removed: rely only on explicit expiration_date
        return timezone.now() > self.expiration_date
    
    @property
    def time_until_expiry(self):
        """Calculate time remaining until expiry in seconds"""
        # AI removed: use only expiration_date
        expiry_time = self.expiration_date
        if not expiry_time:
            return 0
        
        # Ensure timezone consistency
        if expiry_time.tzinfo is None:
            expiry_time = timezone.make_aware(expiry_time)
        
        now = timezone.now()
        time_diff = expiry_time - now
        return max(0, int(time_diff.total_seconds()))
    
    @property
    def expiry_countdown_data(self):
        """Get countdown data for JavaScript timer"""
        seconds = self.time_until_expiry
        if seconds <= 0:
            return {
                'expired': True,
                'hours': 0,
                'minutes': 0,
                'seconds': 0,
                'total_seconds': 0,
                'urgency_level': 'expired',
                'urgency_color': '#dc3545'
            }
        
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        remaining_seconds = seconds % 60
        
        # Calculate urgency level based on time remaining
        if hours <= 6:
            urgency_level = 'critical'
            urgency_color = '#fd7e14'
        elif hours <= 24:
            urgency_level = 'urgent'
            urgency_color = '#ffc107'
        elif hours <= 48:
            urgency_level = 'moderate'
            urgency_color = '#20c997'
        else:
            urgency_level = 'low'
            urgency_color = '#28a745'
        
        return {
            'expired': False,
            'hours': hours,
            'minutes': minutes,
            'seconds': remaining_seconds,
            'total_seconds': seconds,
            'urgency_level': urgency_level,
            'urgency_color': urgency_color,
            'days': hours // 24
        }
    
    def update_ai_prediction(self):
        """AI removed: no prediction is performed. Keep existing values as-is."""
        return {
            'spoilage_time': self.ai_predicted_spoilage,
            'urgency_level': self.spoilage_urgency_level,
        }
    
    @property
    def is_vegetarian(self):
        return self.category == 'vegetarian'
    
    @property
    def requires_van(self):
        """Determine if donation requires van based on weight"""
        return self.weight_kg and self.weight_kg >= 5.0
    
    def calculate_smart_expiry(self):
        """AI removed: no smart expiry. Return the explicit expiration_date."""
        return self.expiration_date
    
    def notify_nearby_ngos(self):
        """Notify nearby NGOs about new food donation using AI dispatch"""
        from ngos.models import NGOProfile
        from .utils import calculate_distance, send_ngo_notification
        
        # Find NGOs within 25km radius
        nearby_ngos = []
        for ngo in NGOProfile.objects.filter(is_active=True, is_verified=True):
            distance = calculate_distance(
                float(self.latitude), float(self.longitude),
                float(ngo.latitude), float(ngo.longitude)
            )
            if distance <= 25:
                nearby_ngos.append({
                    'ngo': ngo,
                    'distance': distance,
                    'has_suitable_vehicle': (
                        ngo.has_van if self.requires_van else ngo.has_bike
                    )
                })
        
        # Sort by vehicle suitability and distance
        nearby_ngos.sort(key=lambda x: (not x['has_suitable_vehicle'], x['distance']))
        
        # Notify top 3 suitable NGOs
        for ngo_data in nearby_ngos[:3]:
            send_ngo_notification(ngo_data['ngo'], self)
    
    def save(self, *args, **kwargs):
        # AI/auto logic removed: do a normal save only
        super().save(*args, **kwargs)

class Connection(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    food_donation = models.ForeignKey(FoodDonation, on_delete=models.CASCADE, related_name='connections')
    beneficiary = models.ForeignKey('beneficiaries.Beneficiary', on_delete=models.CASCADE, related_name='connections')
    ngo = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='managed_connections')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    delivery_notes = models.TextField(blank=True, null=True)
    connected_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.food_donation.title} → {self.beneficiary.name}"
    
    class Meta:
        unique_together = ['food_donation', 'beneficiary']
