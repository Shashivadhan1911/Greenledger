"""
Management command to seed emission reference data
Usage: python manage.py seed_emission_data
"""
from django.core.management.base import BaseCommand
from emissions.models import EmissionReference, AuditRule
from decimal import Decimal


class Command(BaseCommand):
    help = 'Seeds emission reference factors and audit rules'

    def handle(self, *args, **options):
        self.stdout.write('Seeding emission reference data...')
        
        # Clear existing data (optional)
        # EmissionReference.objects.all().delete()
        # AuditRule.objects.all().delete()
        
        # Electricity emission factors
        electricity_factors = [
            {
                'category': 'ELECTRICITY',
                'name': 'Grid Electricity',
                'factor': Decimal('0.82'),
                'unit': 'kWh',
                'region': 'India',
                'source': 'CEA India Grid Emission Factor 2023'
            },
            {
                'category': 'ELECTRICITY',
                'name': 'Solar Power',
                'factor': Decimal('0.05'),
                'unit': 'kWh',
                'region': 'India',
                'source': 'IPCC Guidelines'
            },
        ]
        
        # Fuel emission factors
        fuel_factors = [
            {
                'category': 'FUEL',
                'name': 'Diesel',
                'factor': Decimal('2.68'),
                'unit': 'liters',
                'region': 'India',
                'source': 'IPCC Guidelines for National GHG Inventories'
            },
            {
                'category': 'FUEL',
                'name': 'Petrol',
                'factor': Decimal('2.31'),
                'unit': 'liters',
                'region': 'India',
                'source': 'IPCC Guidelines for National GHG Inventories'
            },
            {
                'category': 'FUEL',
                'name': 'Natural Gas',
                'factor': Decimal('1.93'),
                'unit': 'cubic meters',
                'region': 'India',
                'source': 'IPCC Guidelines'
            },
        ]
        
        # Transport emission factors
        transport_factors = [
            {
                'category': 'TRANSPORT',
                'name': 'Road Transport',
                'factor': Decimal('0.12'),
                'unit': 'km',
                'region': 'India',
                'source': 'GHG Protocol Transport Tool'
            },
            {
                'category': 'TRANSPORT',
                'name': 'Rail Transport',
                'factor': Decimal('0.04'),
                'unit': 'km',
                'region': 'India',
                'source': 'GHG Protocol Transport Tool'
            },
        ]
        
        # Travel emission factors
        travel_factors = [
            {
                'category': 'TRAVEL',
                'name': 'Air Travel (Domestic)',
                'factor': Decimal('0.25'),
                'unit': 'km',
                'region': 'India',
                'source': 'DEFRA Emission Factors'
            },
            {
                'category': 'TRAVEL',
                'name': 'Air Travel (International)',
                'factor': Decimal('0.18'),
                'unit': 'km',
                'region': 'Global',
                'source': 'DEFRA Emission Factors'
            },
        ]
        
        # Combine all factors
        all_factors = (
            electricity_factors + 
            fuel_factors + 
            transport_factors + 
            travel_factors
        )
        
        # Create emission references
        created_count = 0
        for factor_data in all_factors:
            obj, created = EmissionReference.objects.get_or_create(
                category=factor_data['category'],
                name=factor_data['name'],
                region=factor_data['region'],
                defaults={
                    'factor': factor_data['factor'],
                    'unit': factor_data['unit'],
                    'source': factor_data['source'],
                    'is_active': True
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'[OK] Created: {factor_data["name"]} - {factor_data["factor"]} kg CO2e/{factor_data["unit"]}'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'[SKIP] Already exists: {factor_data["name"]}'
                    )
                )
        
        # Create default audit rule
        audit_rule, created = AuditRule.objects.get_or_create(
            name='Default Variance Rule',
            defaults={
                'description': 'Standard variance detection for all vendors',
                'threshold_percentage': Decimal('25.00'),
                'lookback_months': 3,
                'is_active': True
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    f'[OK] Created audit rule: {audit_rule.name} (Threshold: {audit_rule.threshold_percentage}%)'
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    f'[SKIP] Audit rule already exists: {audit_rule.name}'
                )
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n[SUCCESS] Seeding complete! Created {created_count} emission reference factors.'
            )
        )
