"""
Accounts Models
Handles user authentication and role management
"""
from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser
    Supports three role types: Vendor, Enterprise, Admin
    """
    ROLE_CHOICES = [
        ('VENDOR', 'Vendor'),
        ('ENTERPRISE', 'Enterprise User'),
        ('OWNER', 'Company Owner'),
        ('ADMIN', 'Administrator'),
    ]
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='VENDOR',
        help_text='User role determines access permissions'
    )
    
    phone = models.CharField(max_length=15, blank=True, null=True)
    company_name = models.CharField(max_length=200, blank=True, null=True)
    is_approved = models.BooleanField(
        default=False,
        help_text='For vendors: approval status by company owner'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_users'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def is_vendor(self):
        return self.role == 'VENDOR'
    
    def is_enterprise(self):
        return self.role == 'ENTERPRISE'
    
    def is_owner(self):
        return self.role == 'OWNER'
    
    def is_admin_user(self):
        return self.role == 'ADMIN' or self.is_superuser
