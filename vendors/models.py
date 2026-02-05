"""
Vendors Models
Manages vendor profiles and their facilities
"""
from django.db import models
from django.conf import settings


class Vendor(models.Model):
    """
    Vendor profile linked to a User account
    Tracks vendor information and Green Tier status
    """
    TIER_CHOICES = [
        ('GOLD', 'Gold'),
        ('SILVER', 'Silver'),
        ('BRONZE', 'Bronze'),
        ('UNRATED', 'Unrated'),
    ]
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vendor_profile'
    )
    
    company_name = models.CharField(max_length=200)
    registration_number = models.CharField(max_length=100, unique=True)
    industry = models.CharField(max_length=100)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='India')
    postal_code = models.CharField(max_length=20)
    
    contact_person = models.CharField(max_length=200)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=15)
    
    # Green Tier Scoring
    tier = models.CharField(
        max_length=10,
        choices=TIER_CHOICES,
        default='UNRATED',
        help_text='Green Tier based on compliance and emission performance'
    )
    tier_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text='Calculated score (0-100)'
    )
    last_tier_update = models.DateTimeField(null=True, blank=True)
    
    # Approval Workflow
    is_approved = models.BooleanField(
        default=False,
        help_text='Approval status by company owner'
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_vendors'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'vendors'
        verbose_name = 'Vendor'
        verbose_name_plural = 'Vendors'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.company_name} ({self.get_tier_display()})"


class Facility(models.Model):
    """
    A vendor can have multiple facilities/locations
    Each facility can submit separate emission data
    """
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='facilities'
    )
    
    name = models.CharField(max_length=200)
    facility_type = models.CharField(
        max_length=100,
        help_text='e.g., Manufacturing Plant, Warehouse, Office'
    )
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'facilities'
        verbose_name = 'Facility'
        verbose_name_plural = 'Facilities'
        ordering = ['vendor', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.vendor.company_name}"


class Company(models.Model):
    """
    Company master data for vendor registration validation
    Company name and registration number must match exactly during vendor signup
    """
    name = models.CharField(max_length=255, unique=True)
    registration_no = models.CharField(
        max_length=100, 
        unique=True,
        help_text='Company registration number (must match exactly)'
    )
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='India')
    postal_code = models.CharField(max_length=20)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20)
    
    # Company Owner link
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_companies',
        limit_choices_to={'role': 'OWNER'}
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'companies'
        verbose_name = 'Company'
        verbose_name_plural = 'Companies'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.registration_no})"


class VendorApprovalRequest(models.Model):
    """
    Tracks vendor approval requests submitted to company owners
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='approval_requests'
    )
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='approval_requests'
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PENDING'
    )
    
    # Request details
    requested_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_requests'
    )
    rejection_reason = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'vendor_approval_requests'
        verbose_name = 'Vendor Approval Request'
        verbose_name_plural = 'Vendor Approval Requests'
        ordering = ['-requested_at']
    
    def __str__(self):
        return f"{self.vendor.company_name} - {self.status}"


class ActivityLog(models.Model):
    """
    Logs all user activities for monitoring by company owner
    """
    ACTION_TYPES = [
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('REGISTER', 'Registration'),
        ('SUBMIT_DATA', 'Submit Data'),
        ('UPDATE_PROFILE', 'Update Profile'),
        ('APPROVE_VENDOR', 'Approve Vendor'),
        ('REJECT_VENDOR', 'Reject Vendor'),
        ('VIEW_DASHBOARD', 'View Dashboard'),
        ('GENERATE_REPORT', 'Generate Report'),
        ('CLEAR_DATA', 'Clear Data'),
        ('OTHER', 'Other'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='activity_logs'
    )
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'activity_logs'
        verbose_name = 'Activity Log'
        verbose_name_plural = 'Activity Logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['user', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_action_type_display()} - {self.timestamp}"

