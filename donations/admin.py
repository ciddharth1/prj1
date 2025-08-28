from django.contrib import admin
from .models import FoodDonation, Connection

@admin.register(FoodDonation)
class FoodDonationAdmin(admin.ModelAdmin):
    list_display = ['title', 'donor', 'category', 'status', 'created_at', 'expiration_date']
    list_filter = ['category', 'status', 'created_at']
    search_fields = ['title', 'description', 'donor__username']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Connection)
class ConnectionAdmin(admin.ModelAdmin):
    list_display = ['food_donation', 'beneficiary', 'ngo', 'status', 'connected_at']
    list_filter = ['status', 'connected_at']
    search_fields = ['food_donation__title', 'beneficiary__name', 'ngo__username']
    readonly_fields = ['connected_at']
