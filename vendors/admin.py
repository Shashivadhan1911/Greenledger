"""
Vendors Admin Configuration
"""
from django.contrib import admin
from .models import Vendor, Facility


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    """Vendor admin"""
    list_display = ['company_name', 'registration_number', 'tier', 'tier_score', 'is_active', 'created_at']
    list_filter = ['tier', 'is_active', 'industry', 'country']
    search_fields = ['company_name', 'registration_number', 'contact_person']
    readonly_fields = ['tier_score', 'last_tier_update', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Company Information', {
            'fields': ('user', 'company_name', 'registration_number', 'industry')
        }),
        ('Address', {
            'fields': ('address', 'city', 'state', 'country', 'postal_code')
        }),
        ('Contact', {
            'fields': ('contact_person', 'contact_email', 'contact_phone')
        }),
        ('Green Tier', {
            'fields': ('tier', 'tier_score', 'last_tier_update')
        }),
        ('Status', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    """Facility admin"""
    list_display = ['name', 'vendor', 'facility_type', 'city', 'is_active']
    list_filter = ['is_active', 'facility_type']
    search_fields = ['name', 'vendor__company_name', 'city']
