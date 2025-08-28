from django import forms
from django.utils import timezone
from datetime import timedelta
from .models import FoodDonation

class FoodDonationForm(forms.ModelForm):
    def clean_weight_kg(self):
        weight_kg = self.cleaned_data.get('weight_kg')
        if weight_kg is None or weight_kg <= 0:
            return 1.0  # Default weight instead of raising error
        return weight_kg
    
    def clean(self):
        cleaned_data = super().clean()
        latitude = cleaned_data.get('latitude')
        longitude = cleaned_data.get('longitude')
        cooking_time = cleaned_data.get('cooking_time')
        expiration_date = cleaned_data.get('expiration_date')
        
        # Set default weight if not provided
        if not cleaned_data.get('weight_kg'):
            cleaned_data['weight_kg'] = 1.0
        
        # Set default cooking_time if not provided
        if not cooking_time:
            cooking_time = timezone.now()
            cleaned_data['cooking_time'] = cooking_time

        # Set default expiration_date if not provided (24 hours after cooking_time)
        if not expiration_date:
            cleaned_data['expiration_date'] = cooking_time + timedelta(hours=24)

        # Set default coordinates if not provided
        if not latitude or not longitude:
            cleaned_data['latitude'] = 28.6139  # Delhi default
            cleaned_data['longitude'] = 77.2090
        
        # Validate coordinates if provided
        if latitude is not None:
            if latitude < -90 or latitude > 90:
                raise forms.ValidationError({
                    'latitude': 'Latitude must be between -90 and 90 degrees.'
                })
        
        if longitude is not None:
            if longitude < -180 or longitude > 180:
                raise forms.ValidationError({
                    'longitude': 'Longitude must be between -180 and 180 degrees.'
                })
        
        return cleaned_data
    class Meta:
        model = FoodDonation
        fields = ['title', 'description', 'category', 'food_type', 'food_subtype', 'quantity', 'weight_kg', 
                 'cooking_time', 'expiration_date', 'storage_temperature', 'packaging_condition',
                 'location_name', 'latitude', 'longitude', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Fresh Vegetables, Cooked Rice'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe the food items, ingredients, and any special notes'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'food_type': forms.Select(attrs={'class': 'form-control'}),
            'food_subtype': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., apple, chicken, milk (optional)'}),
            'quantity': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 5 kg, 10 servings, 2 boxes'}),
            'weight_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '0.1', 'placeholder': 'e.g., 2.5', 'required': True}),
            'cooking_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'expiration_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'storage_temperature': forms.Select(attrs={'class': 'form-control'}),
            'packaging_condition': forms.Select(attrs={'class': 'form-control'}),
            'location_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Downtown Kitchen, Community Center'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': 'e.g., 40.7128'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001', 'placeholder': 'e.g., -74.0060'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }
        help_texts = {
            'food_type': 'Select the specific type of food.',
            'weight_kg': 'Weight in kilograms. This helps determine vehicle requirements (>5kg needs van).',
            'cooking_time': 'When was this food prepared?',
            'storage_temperature': 'Current storage condition.',
            'packaging_condition': 'Packaging type.',
            'location_name': 'Enter a descriptive name for the pickup location.',
            'latitude': 'Latitude coordinate (-90 to 90). Use the "Use Current Location" button for automatic detection.',
            'longitude': 'Longitude coordinate (-180 to 180). Use the "Use Current Location" button for automatic detection.',
            'image': 'Upload a photo to help recipients identify the food items.',
        }



