from django.contrib import admin
from .models import NGOProfile, DeliveryTracking

@admin.register(NGOProfile)
class NGOProfileAdmin(admin.ModelAdmin):
    list_display = ['organization_name', 'contact_person', 'phone_number', 'email', 'is_verified', 'is_active']
    list_filter = ['is_verified', 'is_active', 'created_at']
    search_fields = ['organization_name', 'contact_person', 'phone_number', 'email']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(DeliveryTracking)
class DeliveryTrackingAdmin(admin.ModelAdmin):
    list_display = ['food_donation', 'beneficiary', 'volunteer', 'ngo', 'status', 'assigned_at']
    list_filter = ['status', 'assigned_at']
    search_fields = ['food_donation__title', 'beneficiary__name', 'ngo__organization_name']
    readonly_fields = ['assigned_at', 'last_location_update']
