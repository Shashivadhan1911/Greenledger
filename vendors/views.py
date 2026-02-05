"""
Vendors Views
Handles vendor and enterprise dashboards, emission submissions
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Avg, Count
from decimal import Decimal
from .models import Vendor, Facility
from emissions.models import EmissionLog
from emissions.services import process_emission_submission, EmissionCalculator
from compliance.scoring import GreenTierScoring
from reports.pdf_generator import PDFCertificateGenerator, PDFReportGenerator


@login_required
def vendor_dashboard(request):
    """
    Vendor dashboard showing emission history and tier status
    """
    if not request.user.is_vendor():
        messages.error(request, 'Access denied. Vendor access only.')
        return redirect('accounts:dashboard')
    
    # Get or create vendor profile
    try:
        vendor = request.user.vendor_profile
    except Vendor.DoesNotExist:
        messages.warning(request, 'Please complete your vendor profile.')
        return redirect('vendors:create_profile')
    
    # Get all emission logs for statistics (before slicing)
    all_emission_logs = EmissionLog.objects.filter(vendor=vendor)
    
    # Calculate statistics on full queryset
    total_emissions = all_emission_logs.aggregate(total=Sum('total_emissions'))['total'] or Decimal('0')
    avg_emissions = all_emission_logs.aggregate(avg=Avg('total_emissions'))['avg'] or Decimal('0')
    flagged_count = all_emission_logs.filter(variance_flag=True).count()
    
    # Get recent emission logs for display (limit to 12)
    emission_logs = all_emission_logs.order_by('-reporting_year', '-reporting_month')[:12]
    
    # ===== CHART DATA PREPARATION =====
    
    # 1. Monthly Emissions Line Chart (Last 12 months)
    monthly_data = all_emission_logs.order_by('reporting_year', 'reporting_month')[:12]
    chart_labels = [f"{log.reporting_month}/{log.reporting_year}" for log in monthly_data]
    chart_emissions = [float(log.total_emissions) for log in monthly_data]
    
    # 2. Emissions by Category - Pie Chart
    total_electricity = all_emission_logs.aggregate(total=Sum('electricity_emissions'))['total'] or Decimal('0')
    total_fuel = all_emission_logs.aggregate(total=Sum('fuel_emissions'))['total'] or Decimal('0')
    total_transport = all_emission_logs.aggregate(total=Sum('transport_emissions'))['total'] or Decimal('0')
    
    category_labels = ['Electricity', 'Fuel', 'Transport']
    category_data = [float(total_electricity), float(total_fuel), float(total_transport)]
    
    # 3. Usage vs Emissions - Bar Chart (Recent 6 months)
    recent_6_months = all_emission_logs.order_by('-reporting_year', '-reporting_month')[:6]
    usage_labels = [f"{log.reporting_month}/{log.reporting_year}" for log in reversed(list(recent_6_months))]
    electricity_usage_data = [float(log.electricity_usage) for log in reversed(list(recent_6_months))]
    fuel_usage_data = [float(log.fuel_usage) for log in reversed(list(recent_6_months))]
    transport_distance_data = [float(log.transport_distance) for log in reversed(list(recent_6_months))]
    
    # 4. Emission Breakdown by Month - Stacked Bar Chart
    monthly_breakdown_labels = usage_labels
    monthly_electricity_emissions = [float(log.electricity_emissions) for log in reversed(list(recent_6_months))]
    monthly_fuel_emissions = [float(log.fuel_emissions) for log in reversed(list(recent_6_months))]
    monthly_transport_emissions = [float(log.transport_emissions) for log in reversed(list(recent_6_months))]
    
    context = {
        'vendor': vendor,
        'emission_logs': emission_logs,
        'total_emissions': total_emissions,
        'avg_emissions': avg_emissions,
        'flagged_count': flagged_count,
        
        # Chart Data
        'chart_labels': chart_labels,
        'chart_emissions': chart_emissions,
        'category_labels': category_labels,
        'category_data': category_data,
        'usage_labels': usage_labels,
        'electricity_usage_data': electricity_usage_data,
        'fuel_usage_data': fuel_usage_data,
        'transport_distance_data': transport_distance_data,
        'monthly_breakdown_labels': monthly_breakdown_labels,
        'monthly_electricity_emissions': monthly_electricity_emissions,
        'monthly_fuel_emissions': monthly_fuel_emissions,
        'monthly_transport_emissions': monthly_transport_emissions,
        'total_electricity': total_electricity,
        'total_fuel': total_fuel,
        'total_transport': total_transport,
    }
    
    return render(request, 'vendors/vendor_dashboard.html', context)


@login_required
def enterprise_dashboard(request):
    """
    Enterprise dashboard showing all vendors and aggregated data
    """
    if not request.user.is_enterprise():
        messages.error(request, 'Access denied. Enterprise access only.')
        return redirect('accounts:dashboard')
    
    # Get all vendors
    vendors = Vendor.objects.filter(is_active=True)
    
    # Tier distribution
    tier_distribution = vendors.values('tier').annotate(count=Count('id'))
    
    # Total Scope-3 emissions
    total_scope3 = EmissionLog.objects.aggregate(total=Sum('total_emissions'))['total'] or Decimal('0')
    
    # Recent submissions
    recent_submissions = EmissionLog.objects.select_related('vendor').order_by('-submitted_at')[:20]
    
    # Vendors requiring audit
    audit_required = EmissionLog.objects.filter(
        status='AUDIT_REQUIRED'
    ).select_related('vendor').order_by('-submitted_at')[:10]
    
    # ===== CHART DATA PREPARATION =====
    
    # 1. Tier Distribution - Pie Chart
    tier_labels = []
    tier_counts = []
    for tier in tier_distribution:
        tier_display = dict(Vendor.TIER_CHOICES).get(tier['tier'], tier['tier'])
        tier_labels.append(tier_display)
        tier_counts.append(tier['count'])
    
    # 2. Top 10 Emitters - Bar Chart
    top_emitters = vendors.annotate(
        total_emissions=Sum('emission_logs__total_emissions')
    ).order_by('-total_emissions')[:10]
    
    emitter_labels = [vendor.company_name for vendor in top_emitters]
    emitter_data = [float(vendor.total_emissions or 0) for vendor in top_emitters]
    
    # 3. Monthly Aggregated Emissions - Line Chart
    from django.db.models.functions import TruncMonth
    monthly_aggregated = EmissionLog.objects.annotate(
        month=TruncMonth('submitted_at')
    ).values('month').annotate(
        total=Sum('total_emissions')
    ).order_by('month')[:12]
    
    monthly_labels = [item['month'].strftime('%b %Y') for item in monthly_aggregated]
    monthly_totals = [float(item['total']) for item in monthly_aggregated]
    
    # 4. Category Breakdown (All Vendors) - Doughnut Chart
    total_electricity_all = EmissionLog.objects.aggregate(total=Sum('electricity_emissions'))['total'] or Decimal('0')
    total_fuel_all = EmissionLog.objects.aggregate(total=Sum('fuel_emissions'))['total'] or Decimal('0')
    total_transport_all = EmissionLog.objects.aggregate(total=Sum('transport_emissions'))['total'] or Decimal('0')
    
    category_labels_all = ['Electricity', 'Fuel', 'Transport']
    category_data_all = [float(total_electricity_all), float(total_fuel_all), float(total_transport_all)]
    
    context = {
        'vendors': vendors,
        'tier_distribution': tier_distribution,
        'total_scope3': total_scope3,
        'recent_submissions': recent_submissions,
        'audit_required': audit_required,
        
        # Chart Data
        'tier_labels': tier_labels,
        'tier_counts': tier_counts,
        'emitter_labels': emitter_labels,
        'emitter_data': emitter_data,
        'monthly_labels': monthly_labels,
        'monthly_totals': monthly_totals,
        'category_labels_all': category_labels_all,
        'category_data_all': category_data_all,
    }
    
    return render(request, 'vendors/enterprise_dashboard.html', context)


@login_required
def submit_emission(request):
    """
    Vendor emission data submission form
    """
    if not request.user.is_vendor():
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    try:
        vendor = request.user.vendor_profile
    except Vendor.DoesNotExist:
        messages.error(request, 'Vendor profile not found.')
        return redirect('vendors:create_profile')
    
    facilities = vendor.facilities.filter(is_active=True)
    
    if request.method == 'POST':
        facility_id = request.POST.get('facility')
        reporting_month = int(request.POST.get('reporting_month'))
        reporting_year = int(request.POST.get('reporting_year'))
        electricity_usage = Decimal(request.POST.get('electricity_usage', '0'))
        fuel_usage = Decimal(request.POST.get('fuel_usage', '0'))
        transport_distance = Decimal(request.POST.get('transport_distance', '0'))
        
        # Get facility
        facility = None
        if facility_id:
            facility = get_object_or_404(Facility, id=facility_id, vendor=vendor)
        
        # Process submission
        result = process_emission_submission(
            vendor=vendor,
            facility=facility,
            reporting_month=reporting_month,
            reporting_year=reporting_year,
            electricity_usage=electricity_usage,
            fuel_usage=fuel_usage,
            transport_distance=transport_distance,
            user=request.user
        )
        
        emission_log = result['emission_log']
        
        # Update vendor tier
        GreenTierScoring.update_vendor_tier(vendor)
        
        if emission_log.variance_flag:
            messages.warning(
                request,
                f'Submission recorded but flagged for audit. Variance: {emission_log.variance_percentage}%'
            )
        else:
            messages.success(request, 'Emission data submitted successfully!')
        
        return redirect('vendors:vendor_dashboard')
    
    context = {
        'vendor': vendor,
        'facilities': facilities,
    }
    
    return render(request, 'vendors/submit_emission.html', context)


@login_required
def simulate_reduction(request):
    """
    Scenario simulation: What-if analysis
    """
    if not request.user.is_vendor():
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    try:
        vendor = request.user.vendor_profile
    except Vendor.DoesNotExist:
        messages.error(request, 'Vendor profile not found.')
        return redirect('vendors:create_profile')
    
    # Get latest emission log
    latest_log = EmissionLog.objects.filter(vendor=vendor).order_by('-reporting_year', '-reporting_month').first()
    
    simulation_result = None
    
    if request.method == 'POST' and latest_log:
        electricity_reduction = Decimal(request.POST.get('electricity_reduction', '0'))
        fuel_reduction = Decimal(request.POST.get('fuel_reduction', '0'))
        transport_reduction = Decimal(request.POST.get('transport_reduction', '0'))
        
        reduction_percentages = {
            'electricity': electricity_reduction,
            'fuel': fuel_reduction,
            'transport': transport_reduction,
        }
        
        simulation_result = EmissionCalculator.simulate_reduction(latest_log, reduction_percentages)
    
    context = {
        'vendor': vendor,
        'latest_log': latest_log,
        'simulation_result': simulation_result,
    }
    
    return render(request, 'vendors/simulate_reduction.html', context)


@login_required
def generate_certificate(request, log_id):
    """
    Generate PDF certificate for a specific emission log
    """
    if not request.user.is_vendor():
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    try:
        vendor = request.user.vendor_profile
    except Vendor.DoesNotExist:
        messages.error(request, 'Vendor profile not found.')
        return redirect('vendors:vendor_dashboard')
    
    emission_log = get_object_or_404(EmissionLog, id=log_id, vendor=vendor)
    
    # Generate certificate
    report = PDFCertificateGenerator.generate_certificate(
        vendor=vendor,
        reporting_month=emission_log.reporting_month,
        reporting_year=emission_log.reporting_year,
        user=request.user
    )
    
    messages.success(request, 'Certificate generated successfully!')
    
    # In production, you would serve the file or provide download link
    return redirect('vendors:vendor_dashboard')


@login_required
def create_profile(request):
    """
    Create vendor profile (simplified version)
    """
    if not request.user.is_vendor():
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    # Check if profile already exists
    if hasattr(request.user, 'vendor_profile'):
        messages.info(request, 'Profile already exists.')
        return redirect('vendors:vendor_dashboard')
    
    if request.method == 'POST':
        # Create vendor profile
        vendor = Vendor.objects.create(
            user=request.user,
            company_name=request.POST.get('company_name'),
            registration_number=request.POST.get('registration_number'),
            industry=request.POST.get('industry'),
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            state=request.POST.get('state'),
            postal_code=request.POST.get('postal_code'),
            contact_person=request.POST.get('contact_person'),
            contact_email=request.POST.get('contact_email'),
            contact_phone=request.POST.get('contact_phone'),
        )
        
        messages.success(request, 'Vendor profile created successfully!')
        return redirect('vendors:vendor_dashboard')
    
    return render(request, 'vendors/create_profile.html')
