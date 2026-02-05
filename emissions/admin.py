"""
Emissions Admin Configuration
"""
from django.contrib import admin
from .models import EmissionReference, EmissionLog, AuditRule


@admin.register(EmissionReference)
class EmissionReferenceAdmin(admin.ModelAdmin):
    """Emission Reference admin"""
    list_display = ['name', 'category', 'factor', 'unit', 'region', 'is_active']
    list_filter = ['category', 'region', 'is_active']
    search_fields = ['name', 'source']


@admin.register(EmissionLog)
class EmissionLogAdmin(admin.ModelAdmin):
    """Emission Log admin"""
    list_display = ['vendor', 'reporting_month', 'reporting_year', 'total_emissions', 'status', 'variance_flag', 'submitted_at']
    list_filter = ['status', 'variance_flag', 'reporting_year']
    search_fields = ['vendor__company_name']
    readonly_fields = ['electricity_emissions', 'fuel_emissions', 'transport_emissions', 'total_emissions', 'submitted_at', 'updated_at']
    
    fieldsets = (
        ('Reporting Period', {
            'fields': ('vendor', 'facility', 'reporting_month', 'reporting_year')
        }),
        ('Input Data', {
            'fields': ('electricity_usage', 'fuel_usage', 'transport_distance')
        }),
        ('Calculated Emissions', {
            'fields': ('electricity_emissions', 'fuel_emissions', 'transport_emissions', 'total_emissions')
        }),
        ('Audit & Compliance', {
            'fields': ('status', 'variance_flag', 'variance_percentage', 'audit_notes')
        }),
        ('Metadata', {
            'fields': ('submitted_by', 'submitted_at', 'updated_at')
        }),
    )


@admin.register(AuditRule)
class AuditRuleAdmin(admin.ModelAdmin):
    """Audit Rule admin"""
    list_display = ['name', 'threshold_percentage', 'lookback_months', 'is_active']
    list_filter = ['is_active']
