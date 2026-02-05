"""
Reports Admin Configuration
"""
from django.contrib import admin
from .models import ComplianceReport


@admin.register(ComplianceReport)
class ComplianceReportAdmin(admin.ModelAdmin):
    """Compliance Report admin"""
    list_display = ['vendor', 'report_type', 'reporting_period', 'tier_at_generation', 'generated_at']
    list_filter = ['report_type', 'tier_at_generation', 'generated_at']
    search_fields = ['vendor__company_name', 'file_name']
    readonly_fields = ['generated_at']
