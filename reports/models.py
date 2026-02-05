"""
Reports Models
Manages generated compliance reports and certificates
"""
from django.db import models
from vendors.models import Vendor


class ComplianceReport(models.Model):
    """
    Generated PDF compliance reports
    Stores metadata and file path
    """
    REPORT_TYPE_CHOICES = [
        ('MONTHLY', 'Monthly Emission Report'),
        ('QUARTERLY', 'Quarterly Summary'),
        ('ANNUAL', 'Annual Report'),
        ('CERTIFICATE', 'Green Tier Certificate'),
    ]
    
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='reports'
    )
    
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES)
    reporting_period = models.CharField(
        max_length=50,
        help_text='e.g., January 2024, Q1 2024'
    )
    
    file_path = models.FileField(
        upload_to='reports/%Y/%m/',
        help_text='Path to generated PDF file'
    )
    file_name = models.CharField(max_length=200)
    
    total_emissions = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        null=True,
        blank=True
    )
    tier_at_generation = models.CharField(max_length=10, blank=True)
    
    generated_at = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True
    )
    
    class Meta:
        db_table = 'compliance_reports'
        verbose_name = 'Compliance Report'
        verbose_name_plural = 'Compliance Reports'
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"{self.vendor.company_name} - {self.report_type} - {self.reporting_period}"
