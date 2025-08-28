from django.db import models
from django.conf import settings

class Beneficiary(models.Model):
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=200)
    phone_number = models.CharField(max_length=15)
    address = models.TextField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    number_of_dependents = models.PositiveIntegerField(default=1)
    dietary_preference = models.CharField(max_length=15, choices=[
        ('vegetarian', 'Vegetarian'),
        ('non_vegetarian', 'Non-Vegetarian'),
        ('no_preference', 'No Preference'),
    ], default='no_preference')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.contact_person}"
    
    @property
    def is_vegetarian_preference(self):
        return self.dietary_preference == 'vegetarian'
