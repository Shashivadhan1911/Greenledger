"""
Compliance Models
Tracks vendor compliance history and scoring
"""
from django.db import models
from vendors.models import Vendor


class ComplianceScore(models.Model):
    """
    Historical record of vendor Green Tier scores
    Tracks score changes over time for audit trail
    """
    vendor = models.ForeignKey(
        Vendor,
        on_delete=models.CASCADE,
        related_name='compliance_scores'
    )
    
    # Scoring Components (0-100 each)
    data_completeness_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text='Score based on data submission completeness'
    )
    emission_reduction_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text='Score based on emission reduction trend'
    )
    timeliness_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text='Score based on timely submissions'
    )
    
    # Weighted Total Score
    total_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text='Weighted total score (0-100)'
    )
    
    # Resulting Tier
    tier = models.CharField(
        max_length=10,
        choices=Vendor.TIER_CHOICES,
        default='UNRATED'
    )
    
    # Metadata
    calculated_at = models.DateTimeField(auto_now_add=True)
    calculation_notes = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'compliance_scores'
        verbose_name = 'Compliance Score'
        verbose_name_plural = 'Compliance Scores'
        ordering = ['-calculated_at']
    
    def __str__(self):
        return f"{self.vendor.company_name} - {self.tier} ({self.total_score})"
