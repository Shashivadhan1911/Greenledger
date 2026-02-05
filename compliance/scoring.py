"""
Compliance Scoring Engine
Rule-based Green Tier scoring system
NO AI - Pure business logic based on defined criteria
"""
from decimal import Decimal
from django.utils import timezone
from django.db.models import Count, Avg
from datetime import datetime, timedelta
from vendors.models import Vendor
from emissions.models import EmissionLog
from .models import ComplianceScore


class GreenTierScoring:
    """
    Calculates vendor Green Tier based on three criteria:
    1. Data Completeness (30%)
    2. Emission Reduction (50%)
    3. Timeliness (20%)
    """
    
    # Scoring weights
    WEIGHT_COMPLETENESS = Decimal('0.30')
    WEIGHT_REDUCTION = Decimal('0.50')
    WEIGHT_TIMELINESS = Decimal('0.20')
    
    # Tier thresholds
    TIER_THRESHOLDS = {
        'GOLD': Decimal('80.00'),
        'SILVER': Decimal('60.00'),
        'BRONZE': Decimal('40.00'),
    }
    
    @staticmethod
    def calculate_data_completeness_score(vendor, months_to_check=6):
        """
        Score based on how many months of data have been submitted
        
        Args:
            vendor: Vendor instance
            months_to_check: Number of recent months to evaluate
        
        Returns:
            Decimal: Score 0-100
        """
        # Count submissions in last N months
        cutoff_date = timezone.now() - timedelta(days=months_to_check * 30)
        
        submitted_count = EmissionLog.objects.filter(
            vendor=vendor,
            submitted_at__gte=cutoff_date
        ).count()
        
        # Calculate percentage
        completeness_percentage = min(
            (Decimal(submitted_count) / Decimal(months_to_check)) * Decimal('100'),
            Decimal('100')
        )
        
        return round(completeness_percentage, 2)
    
    @staticmethod
    def calculate_emission_reduction_score(vendor, lookback_months=3):
        """
        Score based on emission reduction trend
        Compares recent average vs previous average
        
        Args:
            vendor: Vendor instance
            lookback_months: Months to compare
        
        Returns:
            Decimal: Score 0-100
        """
        all_logs = EmissionLog.objects.filter(
            vendor=vendor
        ).order_by('-reporting_year', '-reporting_month')
        
        if all_logs.count() < lookback_months * 2:
            # Not enough data for trend analysis
            return Decimal('50.00')  # Neutral score
        
        # Split into recent and previous periods
        recent_logs = all_logs[:lookback_months]
        previous_logs = all_logs[lookback_months:lookback_months*2]
        
        recent_avg = recent_logs.aggregate(
            avg=Avg('total_emissions')
        )['avg'] or Decimal('0')
        
        previous_avg = previous_logs.aggregate(
            avg=Avg('total_emissions')
        )['avg'] or Decimal('0')
        
        if previous_avg == 0:
            return Decimal('50.00')
        
        # Calculate reduction percentage
        reduction_percent = ((previous_avg - recent_avg) / previous_avg) * Decimal('100')
        
        # Convert to score (0-100)
        # Reduction of 20% or more = 100 points
        # No change = 50 points
        # Increase = lower score
        if reduction_percent >= 20:
            score = Decimal('100.00')
        elif reduction_percent >= 0:
            # Linear scale: 0% reduction = 50, 20% reduction = 100
            score = Decimal('50') + (reduction_percent / Decimal('20')) * Decimal('50')
        else:
            # Emissions increased - penalize
            # -20% or worse = 0 points
            score = max(Decimal('50') + (reduction_percent / Decimal('20')) * Decimal('50'), Decimal('0'))
        
        return round(score, 2)
    
    @staticmethod
    def calculate_timeliness_score(vendor, months_to_check=6):
        """
        Score based on timely submission
        Assumes submissions should be made by 10th of following month
        
        Args:
            vendor: Vendor instance
            months_to_check: Number of recent months to evaluate
        
        Returns:
            Decimal: Score 0-100
        """
        recent_logs = EmissionLog.objects.filter(
            vendor=vendor
        ).order_by('-reporting_year', '-reporting_month')[:months_to_check]
        
        if not recent_logs.exists():
            return Decimal('0.00')
        
        on_time_count = 0
        total_count = recent_logs.count()
        
        for log in recent_logs:
            # Calculate deadline (10th of following month)
            deadline = datetime(
                log.reporting_year if log.reporting_month < 12 else log.reporting_year + 1,
                log.reporting_month + 1 if log.reporting_month < 12 else 1,
                10
            )
            
            # Check if submitted before deadline
            if log.submitted_at.replace(tzinfo=None) <= deadline:
                on_time_count += 1
        
        timeliness_percentage = (Decimal(on_time_count) / Decimal(total_count)) * Decimal('100')
        return round(timeliness_percentage, 2)
    
    @staticmethod
    def calculate_total_score(vendor):
        """
        Calculate weighted total score and determine tier
        
        Args:
            vendor: Vendor instance
        
        Returns:
            dict: {
                'data_completeness_score': Decimal,
                'emission_reduction_score': Decimal,
                'timeliness_score': Decimal,
                'total_score': Decimal,
                'tier': str
            }
        """
        # Calculate individual scores
        completeness = GreenTierScoring.calculate_data_completeness_score(vendor)
        reduction = GreenTierScoring.calculate_emission_reduction_score(vendor)
        timeliness = GreenTierScoring.calculate_timeliness_score(vendor)
        
        # Calculate weighted total
        total = (
            completeness * GreenTierScoring.WEIGHT_COMPLETENESS +
            reduction * GreenTierScoring.WEIGHT_REDUCTION +
            timeliness * GreenTierScoring.WEIGHT_TIMELINESS
        )
        
        # Determine tier
        if total >= GreenTierScoring.TIER_THRESHOLDS['GOLD']:
            tier = 'GOLD'
        elif total >= GreenTierScoring.TIER_THRESHOLDS['SILVER']:
            tier = 'SILVER'
        elif total >= GreenTierScoring.TIER_THRESHOLDS['BRONZE']:
            tier = 'BRONZE'
        else:
            tier = 'UNRATED'
        
        return {
            'data_completeness_score': completeness,
            'emission_reduction_score': reduction,
            'timeliness_score': timeliness,
            'total_score': round(total, 2),
            'tier': tier,
        }
    
    @staticmethod
    def update_vendor_tier(vendor):
        """
        Calculate and update vendor's Green Tier
        Creates a compliance score record for audit trail
        
        Args:
            vendor: Vendor instance
        
        Returns:
            ComplianceScore instance
        """
        scores = GreenTierScoring.calculate_total_score(vendor)
        
        # Create compliance score record
        compliance_score = ComplianceScore.objects.create(
            vendor=vendor,
            data_completeness_score=scores['data_completeness_score'],
            emission_reduction_score=scores['emission_reduction_score'],
            timeliness_score=scores['timeliness_score'],
            total_score=scores['total_score'],
            tier=scores['tier'],
            calculation_notes=f"Calculated at {timezone.now()}"
        )
        
        # Update vendor tier
        vendor.tier = scores['tier']
        vendor.tier_score = scores['total_score']
        vendor.last_tier_update = timezone.now()
        vendor.save()
        
        return compliance_score


def recalculate_all_vendor_tiers():
    """
    Batch recalculate tiers for all active vendors
    Useful for periodic tier updates
    """
    active_vendors = Vendor.objects.filter(is_active=True)
    results = []
    
    for vendor in active_vendors:
        try:
            compliance_score = GreenTierScoring.update_vendor_tier(vendor)
            results.append({
                'vendor': vendor,
                'success': True,
                'tier': compliance_score.tier,
                'score': compliance_score.total_score,
            })
        except Exception as e:
            results.append({
                'vendor': vendor,
                'success': False,
                'error': str(e),
            })
    
    return results
