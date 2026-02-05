"""
Owner Views
Company owner dashboard and vendor management views
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count, Q, Sum
from django.utils import timezone
from datetime import datetime, timedelta
import json
from accounts.decorators import owner_required
from vendors.models import Vendor, VendorApprovalRequest, ActivityLog, Company
from emissions.models import EmissionLog
from vendors.services import ApprovalWorkflow, ActivityLogger, DataCleaner


@owner_required
def owner_dashboard(request):
    """
    Company owner main dashboard
    Shows overview of vendors, pending approvals, and recent activities
    """
    # Get company owner's company
    owner_companies = request.user.owned_companies.all()
    
    # Count statistics
    pending_count = VendorApprovalRequest.objects.filter(
        status='PENDING',
        company__in=owner_companies
    ).count()
    
    approved_vendors_count = Vendor.objects.filter(
        is_approved=True,
        company_name__in=[c.name for c in owner_companies]
    ).count()
    
    total_vendors_count = Vendor.objects.filter(
        company_name__in=[c.name for c in owner_companies]
    ).count()
    

    
    context = {
        'pending_count': pending_count,
        'approved_vendors_count': approved_vendors_count,
        'total_vendors_count': total_vendors_count,

        'owner_companies': owner_companies,
    }
    
    # Log activity
    ActivityLogger.log_activity(
        request.user,
        'VIEW_DASHBOARD',
        'Viewed owner dashboard',
        request
    )
    
    return render(request, 'owner/dashboard.html', context)


@owner_required
def vendor_approvals(request):
    """
    Show pending vendor approval requests
    """
    owner_companies = request.user.owned_companies.all()
    
    pending_requests = VendorApprovalRequest.objects.filter(
        status='PENDING',
        company__in=owner_companies
    ).select_related('vendor', 'vendor__user', 'company').order_by('-requested_at')
    
    context = {
        'pending_requests': pending_requests,
    }
    
    return render(request, 'owner/approvals.html', context)


@owner_required
def approve_vendor_action(request, vendor_id):
    """
    Approve a vendor
    """
    if request.method == 'POST':
        try:
            vendor = ApprovalWorkflow.approve_vendor(vendor_id, request.user)
            messages.success(request, f'Vendor "{vendor.company_name}" has been approved successfully!')
        except Exception as e:
            messages.error(request, f'Error approving vendor: {str(e)}')
    
    return redirect('vendor_approvals')


@owner_required
def reject_vendor_action(request, vendor_id):
    """
    Reject a vendor
    """
    if request.method == 'POST':
        reason = request.POST.get('reason', '')
        try:
            ApprovalWorkflow.reject_vendor(vendor_id, request.user, reason)
            messages.success(request, 'Vendor has been rejected.')
        except Exception as e:
            messages.error(request, f'Error rejecting vendor: {str(e)}')
    
    return redirect('vendor_approvals')


@owner_required
def all_vendors(request):
    """
    List all vendors for the owner's companies
    """
    owner_companies = request.user.owned_companies.all()
    
    vendors = Vendor.objects.filter(
        company_name__in=[c.name for c in owner_companies]
    ).select_related('user').order_by('-created_at')
    
    context = {
        'vendors': vendors,
    }
    
    return render(request, 'owner/vendors_list.html', context)


@owner_required
def vendor_details(request, vendor_id):
    """
    View detailed information about a specific vendor
    """
    vendor = get_object_or_404(Vendor, id=vendor_id)
    
    # Get vendor activities
    activities = ActivityLog.objects.filter(
        user=vendor.user
    ).order_by('-timestamp')[:50]
    
    # Get approval requests
    approval_requests = VendorApprovalRequest.objects.filter(
        vendor=vendor
    ).order_by('-requested_at')
    
    context = {
        'vendor': vendor,
        'activities': activities,
        'approval_requests': approval_requests,
    }
    
    return render(request, 'owner/vendor_details.html', context)


@owner_required
def vendor_statistics(request, vendor_id):
    """
    View statistics and graphs for a specific vendor (Owner viewing vendor's dashboard data)
    """
    vendor = get_object_or_404(Vendor, id=vendor_id)
    
    # Get all emission logs for this vendor
    emission_logs = EmissionLog.objects.filter(
        vendor=vendor
    ).order_by('-reporting_year', '-reporting_month')
    
    # Calculate statistics
    total_emissions = sum([log.total_emissions for log in emission_logs])
    avg_emissions = total_emissions / len(emission_logs) if len(emission_logs) > 0 else 0
    flagged_count = emission_logs.filter(variance_flag=True).count()
    
    # Prepare chart data (last 6 months)
    six_months_ago = timezone.now() - timedelta(days=180)
    recent_logs = emission_logs.filter(
        submitted_at__gte=six_months_ago
    ).order_by('reporting_year', 'reporting_month')
    
    # Chart 1: Monthly Emissions Trend
    chart_labels = []
    chart_emissions = []
    for log in recent_logs:
        chart_labels.append(f"{log.reporting_month}/{log.reporting_year}")
        chart_emissions.append(float(log.total_emissions))
    
    # Chart 2: Emissions by Category (Pie Chart)
    electricity_total = sum([log.electricity_emissions for log in emission_logs])
    fuel_total = sum([log.fuel_emissions for log in emission_logs])
    transport_total = sum([log.transport_emissions for log in emission_logs])
    
    category_labels = ['Electricity', 'Fuel', 'Transport']
    category_data = [float(electricity_total), float(fuel_total), float(transport_total)]
    
    # Chart 3: Usage Metrics (Bar Chart)
    usage_labels = []
    electricity_usage_data = []
    fuel_usage_data = []
    transport_distance_data = []
    
    for log in recent_logs:
        usage_labels.append(f"{log.reporting_month}/{log.reporting_year}")
        electricity_usage_data.append(float(log.electricity_usage))
        fuel_usage_data.append(float(log.fuel_usage))
        transport_distance_data.append(float(log.transport_distance))
    
    # Chart 4: Monthly Emission Breakdown (Stacked Bar)
    monthly_breakdown_labels = []
    monthly_electricity_emissions = []
    monthly_fuel_emissions = []
    monthly_transport_emissions = []
    
    for log in recent_logs:
        monthly_breakdown_labels.append(f"{log.reporting_month}/{log.reporting_year}")
        monthly_electricity_emissions.append(float(log.electricity_emissions))
        monthly_fuel_emissions.append(float(log.fuel_emissions))
        monthly_transport_emissions.append(float(log.transport_emissions))
    
    context = {
        'vendor': vendor,
        'total_emissions': total_emissions,
        'avg_emissions': avg_emissions,
        'flagged_count': flagged_count,
        'emission_logs': emission_logs[:10],  # Recent 10 submissions
        
        # Chart data
        'chart_labels': json.dumps(chart_labels),
        'chart_emissions': json.dumps(chart_emissions),
        'category_labels': json.dumps(category_labels),
        'category_data': json.dumps(category_data),
        'usage_labels': json.dumps(usage_labels),
        'electricity_usage_data': json.dumps(electricity_usage_data),
        'fuel_usage_data': json.dumps(fuel_usage_data),
        'transport_distance_data': json.dumps(transport_distance_data),
        'monthly_breakdown_labels': json.dumps(monthly_breakdown_labels),
        'monthly_electricity_emissions': json.dumps(monthly_electricity_emissions),
        'monthly_fuel_emissions': json.dumps(monthly_fuel_emissions),
        'monthly_transport_emissions': json.dumps(monthly_transport_emissions),
    }
    
    # Log activity
    ActivityLogger.log_activity(
        request.user,
        'VIEW_DASHBOARD',
        f'Viewed vendor statistics for {vendor.company_name}',
        request
    )
    
    return render(request, 'owner/vendor_statistics.html', context)


@owner_required
def all_activities(request):
    """
    View all system activities
    """
    # Get all activities
    activities = ActivityLog.objects.all().select_related('user').order_by('-timestamp')
    
    # Filter options
    action_type = request.GET.get('action_type')
    user_id = request.GET.get('user_id')
    
    if action_type:
        activities = activities.filter(action_type=action_type)
    
    if user_id:
        activities = activities.filter(user_id=user_id)
    
    # Slice limits results to 200 after filtering
    activities = activities[:200]
    
    context = {
        'activities': activities,
        'action_types': ActivityLog.ACTION_TYPES,
    }
    
    return render(request, 'owner/activities.html', context)


@owner_required
def data_management(request):
    """
    Data management and cleanup tools
    """
    owner_companies = request.user.owned_companies.all()
    
    vendors = Vendor.objects.filter(
        company_name__in=[c.name for c in owner_companies]
    ).select_related('user')
    
    total_vendors = vendors.count()
    approved_vendors = vendors.filter(is_approved=True).count()
    pending_vendors = vendors.filter(is_approved=False).count()
    
    context = {
        'vendors': vendors,
        'total_vendors': total_vendors,
        'approved_vendors': approved_vendors,
        'pending_vendors': pending_vendors,
    }
    
    return render(request, 'owner/data_management.html', context)


@owner_required
def clear_vendor_data_action(request, vendor_id):
    """
    Clear data for a specific vendor while preserving credentials
    """
    if request.method == 'POST':
        try:
            result = DataCleaner.clear_vendor_data(vendor_id, preserve_credentials=True)
            
            if result['status'] == 'success':
                messages.success(request, f"{result['message']}. {result['preserved']}")
                
                # Log activity
                vendor = Vendor.objects.get(id=vendor_id)
                ActivityLogger.log_activity(
                    request.user,
                    'CLEAR_DATA',
                    f"Cleared data for vendor: {vendor.company_name} (ID: {vendor_id})",
                    request
                )
            else:
                messages.error(request, 'Failed to clear vendor data.')
        except Exception as e:
            messages.error(request, f'Error clearing vendor data: {str(e)}')
    
    return redirect('data_management')


@owner_required
def clear_all_vendor_data_action(request):
    """
    Clear data for all vendors while preserving credentials
    """
    if request.method == 'POST':
        confirm = request.POST.get('confirm')
        
        if confirm == 'YES_CLEAR_ALL':
            try:
                result = DataCleaner.clear_all_vendor_data(preserve_credentials=True)
                
                if result['status'] == 'success':
                    messages.success(
                        request,
                        f"Cleared data for {result['cleared_count']} vendors. {result['preserved']}"
                    )
                    
                    # Log activity
                    ActivityLogger.log_activity(
                        request.user,
                        'CLEAR_DATA',
                        f"Cleared data for all vendors (count: {result['cleared_count']})",
                        request
                    )
                else:
                    messages.error(request, 'Failed to clear all vendor data.')
            except Exception as e:
                messages.error(request, f'Error clearing all vendor data: {str(e)}')
        else:
            messages.error(request, 'Confirmation text did not match. Data was not cleared.')
    
    return redirect('data_management')
