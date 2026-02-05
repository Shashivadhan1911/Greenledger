"""
Emissions Models
Core ESG data models for emission tracking and reference data
"""
from django.db import models
from vendors.models import Vendor, Facility


class EmissionReference(models.Model):
    """
    Static reference table for emission factors
    NO EXTERNAL APIs - All factors are stored locally
    """
    CATEGORY_CHOICES = [
        ('ELECTRICITY', 'Electricity'),
        ('FUEL', 'Fuel'),
        ('TRANSPORT', 'Transport'),
        ('TRAVEL', 'Travel'),
    ]
    
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    name = models.CharField(
        max_length=200,
        help_text='e.g., Grid Electricity, Diesel, Petrol'
    )
    factor = models.DecimalField(
        max_digits=10,
        decimal_places=6,
        help_text='CO2e emission factor'
    )
    unit = models.CharField(
        max_length=50,
        help_text='e.g., kWh, liters, km'
    )
    region = models.CharField(
        max_length=100,
        default='India',
        help_text='Geographic region for this factor'
    )
    source = models.CharField(
        max_length=200,
        help_text='Reference source (e.g., IPCC, GHG Protocol)'
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'emission_references'
        verbose_name = 'Emission Reference'
        verbose_name_plural = 'Emission References'
        unique_together = ['category', 'name', 'region']
    
    def __str__(self):
        return f"{self.name} - {self.factor} kg CO2e/{self.unit}"


class EmissionLog(models.Model):
    """
    Monthly emission submissions from vendors
    Stores raw input data and calculated CO2e values
    """
    STATUS_CHOICES = [
        ('SUBMITTED', 'Submitted'),
        ('AUDIT_REQUIRED', 'Audit Required'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='emission_logs'
    )
    facility = models.ForeignKey(
        Facility,
        on_delete=models.CASCADE,
        related_name='emission_logs',
        null=True,
        blank=True
    )
    
    # Reporting Period
    reporting_month = models.IntegerField(help_text='Month (1-12)')
    reporting_year = models.IntegerField(help_text='Year (e.g., 2024)')
    
    # Input Data (Raw operational data from vendor)
    electricity_usage = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text='Electricity consumption in kWh'
    )
    fuel_usage = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text='Fuel consumption in liters'
    )
    transport_distance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00,
        help_text='Transport distance in km'
    )
    
    # Calculated Emissions (CO2e in kg)
    electricity_emissions = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        default=0.000,
        help_text='Calculated CO2e from electricity'
    )
    fuel_emissions = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        default=0.000,
        help_text='Calculated CO2e from fuel'
    )
    transport_emissions = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        default=0.000,
        help_text='Calculated CO2e from transport'
    )
    total_emissions = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        default=0.000,
        help_text='Total CO2e emissions in kg'
    )
    
    # Audit & Compliance
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SUBMITTED'
    )
    variance_flag = models.BooleanField(
        default=False,
        help_text='Flagged if deviation exceeds threshold'
    )
    variance_percentage = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Percentage deviation from historical average'
    )
    audit_notes = models.TextField(blank=True, null=True)
    
    # Metadata
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    submitted_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='submitted_emissions'
    )
    
    class Meta:
        db_table = 'emission_logs'
        verbose_name = 'Emission Log'
        verbose_name_plural = 'Emission Logs'
        ordering = ['-reporting_year', '-reporting_month']
        unique_together = ['vendor', 'facility', 'reporting_month', 'reporting_year']
    
    def __str__(self):
        return f"{self.vendor.company_name} - {self.reporting_month}/{self.reporting_year}"


class AuditRule(models.Model):
    """
    Configurable audit rules for variance detection
    Allows dynamic threshold management
    """
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField()
    threshold_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=25.00,
        help_text='Variance threshold (e.g., 25 = 25%)'
    )
    lookback_months = models.IntegerField(
        default=3,
        help_text='Number of previous months to compare'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'audit_rules'
        verbose_name = 'Audit Rule'
        verbose_name_plural = 'Audit Rules'
    
    def __str__(self):
        return f"{self.name} (Threshold: {self.threshold_percentage}%)"
