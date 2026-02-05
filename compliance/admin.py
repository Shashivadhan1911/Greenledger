"""
Compliance Admin Configuration
"""
from django.contrib import admin
from .models import ComplianceScore


@admin.register(ComplianceScore)
class ComplianceScoreAdmin(admin.ModelAdmin):
    """Compliance Score admin"""
    list_display = ['vendor', 'tier', 'total_score', 'calculated_at']
    list_filter = ['tier', 'calculated_at']
    search_fields = ['vendor__company_name']
    readonly_fields = ['calculated_at']
