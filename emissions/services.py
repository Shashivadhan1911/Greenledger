"""
Emissions Services
Pure Python business logic for emission calculations and variance detection
NO AI, NO EXTERNAL APIs - Deterministic, rule-based calculations only
"""
from decimal import Decimal
from django.db.models import Avg
from .models import EmissionReference, EmissionLog, AuditRule


class EmissionCalculator:
    """
    Handles emission calculations using stored emission factors
    All calculations are transparent and auditable
    """
    
    @staticmethod
    def calculate_emissions(electricity_kwh, fuel_liters, transport_km, region='India'):
        """
        Calculate CO2e emissions from operational data
        
        Args:
            electricity_kwh: Electricity consumption in kWh
            fuel_liters: Fuel consumption in liters
            transport_km: Transport distance in km
            region: Geographic region for emission factors
        
        Returns:
            dict: {
                'electricity_emissions': Decimal,
                'fuel_emissions': Decimal,
                'transport_emissions': Decimal,
                'total_emissions': Decimal
            }
        """
        # Fetch emission factors from database
        try:
            electricity_factor = EmissionReference.objects.get(
                category='ELECTRICITY',
                name='Grid Electricity',
                region=region,
                is_active=True
            ).factor
        except EmissionReference.DoesNotExist:
            electricity_factor = Decimal('0.82')  # Default India grid factor
        
        try:
            fuel_factor = EmissionReference.objects.get(
                category='FUEL',
                name='Diesel',
                region=region,
                is_active=True
            ).factor
        except EmissionReference.DoesNotExist:
            fuel_factor = Decimal('2.68')  # Default diesel factor
        
        try:
            transport_factor = EmissionReference.objects.get(
                category='TRANSPORT',
                name='Road Transport',
                region=region,
                is_active=True
            ).factor
        except EmissionReference.DoesNotExist:
            transport_factor = Decimal('0.12')  # Default transport factor
        
        # Calculate emissions (usage × factor = CO2e in kg)
        electricity_emissions = Decimal(electricity_kwh) * electricity_factor
        fuel_emissions = Decimal(fuel_liters) * fuel_factor
        transport_emissions = Decimal(transport_km) * transport_factor
        total_emissions = electricity_emissions + fuel_emissions + transport_emissions
        
        return {
            'electricity_emissions': round(electricity_emissions, 3),
            'fuel_emissions': round(fuel_emissions, 3),
            'transport_emissions': round(transport_emissions, 3),
            'total_emissions': round(total_emissions, 3),
        }
    
    @staticmethod
    def simulate_reduction(current_log, reduction_percentages):
        """
        Scenario simulation: "What if we reduce usage by X%?"
        
        Args:
            current_log: EmissionLog instance
            reduction_percentages: dict with keys 'electricity', 'fuel', 'transport'
        
        Returns:
            dict: Simulated emissions and reduction achieved
        """
        # Calculate reduced usage
        new_electricity = current_log.electricity_usage * (
            Decimal('1') - Decimal(str(reduction_percentages.get('electricity', 0))) / Decimal('100')
        )
        new_fuel = current_log.fuel_usage * (
            Decimal('1') - Decimal(str(reduction_percentages.get('fuel', 0))) / Decimal('100')
        )
        new_transport = current_log.transport_distance * (
            Decimal('1') - Decimal(str(reduction_percentages.get('transport', 0))) / Decimal('100')
        )
        
        # Recalculate emissions
        simulated = EmissionCalculator.calculate_emissions(
            new_electricity,
            new_fuel,
            new_transport
        )
        
        # Calculate reduction
        original_total = current_log.total_emissions
        simulated_total = simulated['total_emissions']
        reduction_kg = original_total - simulated_total
        reduction_percent = (reduction_kg / original_total * Decimal('100')) if original_total > 0 else Decimal('0')
        
        return {
            'simulated_emissions': simulated,
            'original_total': original_total,
            'simulated_total': simulated_total,
            'reduction_kg': round(reduction_kg, 3),
            'reduction_percent': round(reduction_percent, 2),
        }


class VarianceEngine:
    """
    Automated audit logic for detecting anomalies in emission data
    Flags submissions that deviate significantly from historical patterns
    """
    
    @staticmethod
    def check_variance(emission_log):
        """
        Compare current submission with historical average
        Flag if deviation exceeds configured threshold
        
        Args:
            emission_log: EmissionLog instance (newly submitted)
        
        Returns:
            dict: {
                'variance_detected': bool,
                'variance_percentage': Decimal,
                'should_flag': bool,
                'message': str
            }
        """
        # Get active audit rule
        try:
            audit_rule = AuditRule.objects.get(name='Default Variance Rule', is_active=True)
        except AuditRule.DoesNotExist:
            # Create default rule if not exists
            audit_rule = AuditRule.objects.create(
                name='Default Variance Rule',
                description='Default variance detection rule',
                threshold_percentage=Decimal('25.00'),
                lookback_months=3
            )
        
        # Fetch historical data (last N months, excluding current submission)
        historical_logs = EmissionLog.objects.filter(
            vendor=emission_log.vendor,
            facility=emission_log.facility
        ).exclude(
            id=emission_log.id
        ).order_by('-reporting_year', '-reporting_month')[:audit_rule.lookback_months]
        
        if historical_logs.count() < 2:
            # Not enough historical data for comparison
            return {
                'variance_detected': False,
                'variance_percentage': Decimal('0.00'),
                'should_flag': False,
                'message': 'Insufficient historical data for variance analysis'
            }
        
        # Calculate average total emissions from historical data
        avg_emissions = historical_logs.aggregate(
            avg_total=Avg('total_emissions')
        )['avg_total'] or Decimal('0')
        
        if avg_emissions == 0:
            return {
                'variance_detected': False,
                'variance_percentage': Decimal('0.00'),
                'should_flag': False,
                'message': 'No historical emissions to compare'
            }
        
        # Calculate variance percentage
        current_emissions = emission_log.total_emissions
        variance = abs(current_emissions - avg_emissions)
        variance_percentage = (variance / avg_emissions) * Decimal('100')
        
        # Check if variance exceeds threshold
        should_flag = variance_percentage > audit_rule.threshold_percentage
        
        return {
            'variance_detected': True,
            'variance_percentage': round(variance_percentage, 2),
            'should_flag': should_flag,
            'message': f'Variance: {variance_percentage:.2f}% (Threshold: {audit_rule.threshold_percentage}%)',
            'historical_average': round(avg_emissions, 3),
            'current_value': round(current_emissions, 3),
        }
    
    @staticmethod
    def apply_variance_check(emission_log):
        """
        Apply variance check and update emission log status
        
        Args:
            emission_log: EmissionLog instance
        
        Returns:
            Updated emission_log instance
        """
        result = VarianceEngine.check_variance(emission_log)
        
        if result['should_flag']:
            emission_log.variance_flag = True
            emission_log.variance_percentage = result['variance_percentage']
            emission_log.status = 'AUDIT_REQUIRED'
            emission_log.audit_notes = result['message']
        else:
            emission_log.variance_flag = False
            emission_log.variance_percentage = result.get('variance_percentage', Decimal('0.00'))
            emission_log.status = 'SUBMITTED'
        
        emission_log.save()
        return emission_log


def process_emission_submission(vendor, facility, reporting_month, reporting_year,
                                electricity_usage, fuel_usage, transport_distance, user):
    """
    Complete emission submission workflow:
    1. Calculate emissions
    2. Create/update emission log
    3. Run variance check
    4. Return result
    
    This is the main entry point for emission data submission
    """
    # Step 1: Calculate emissions
    emissions = EmissionCalculator.calculate_emissions(
        electricity_usage,
        fuel_usage,
        transport_distance
    )
    
    # Step 2: Create or update emission log
    emission_log, created = EmissionLog.objects.update_or_create(
        vendor=vendor,
        facility=facility,
        reporting_month=reporting_month,
        reporting_year=reporting_year,
        defaults={
            'electricity_usage': electricity_usage,
            'fuel_usage': fuel_usage,
            'transport_distance': transport_distance,
            'electricity_emissions': emissions['electricity_emissions'],
            'fuel_emissions': emissions['fuel_emissions'],
            'transport_emissions': emissions['transport_emissions'],
            'total_emissions': emissions['total_emissions'],
            'submitted_by': user,
        }
    )
    
    # Step 3: Run variance check
    emission_log = VarianceEngine.apply_variance_check(emission_log)
    
    return {
        'emission_log': emission_log,
        'created': created,
        'emissions': emissions,
    }
