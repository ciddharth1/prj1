from django.contrib import admin
from .models import Beneficiary

@admin.register(Beneficiary)
class BeneficiaryAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'phone_number', 'number_of_dependents', 'dietary_preference', 'is_active']
    list_filter = ['dietary_preference', 'is_active', 'created_at']
    search_fields = ['name', 'contact_person', 'phone_number', 'address']
    readonly_fields = ['created_at', 'updated_at']
