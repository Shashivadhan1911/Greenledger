"""
Vendor Registration Views
Enhanced vendor registration with company validation and approval workflow
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from accounts.models import User
from vendors.models import Vendor, Company
from vendors.services import CompanyMatcher, ApprovalWorkflow, ActivityLogger


def vendor_register(request):
    """
    Vendor registration with company name and registration number validation
    Both fields must match exactly with a company in the database
    """
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        # Extract form data
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        # Company identification (registration number only)
        registration_no = request.POST.get('registration_no')
        
        # Additional vendor fields
        industry = request.POST.get('industry', '')
        address = request.POST.get('address', '')
        city = request.POST.get('city', '')
        state = request.POST.get('state', '')
        postal_code = request.POST.get('postal_code', '')
        contact_person = request.POST.get('contact_person', '')
        contact_phone = request.POST.get('contact_phone', '')
        
        # Validation
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'vendors/vendor_register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'vendors/vendor_register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'vendors/vendor_register.html')
        
        # CRITICAL: Validate and fetch company by registration number
        try:
            company = Company.objects.get(registration_no=registration_no)
            company_name = company.name  # Auto-fetch company name
        except Company.DoesNotExist:
            messages.error(
                request,
                f'No company found with registration number: {registration_no}. '
                'Please ensure you\'re using the exact registration number provided by your company owner.'
            )
            return render(request, 'vendors/vendor_register.html')
        
        # All validations passed - create user and vendor account
        try:
            with transaction.atomic():
                # Create user account (INACTIVE until approved)
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    role='VENDOR',
                    company_name=company_name,
                    is_approved=False,  # PENDING APPROVAL
                    is_active=True  # User can login but has limited access
                )
                
                # Create vendor profile
                vendor = Vendor.objects.create(
                    user=user,
                    company_name=company_name,
                    registration_number=registration_no,
                    industry=industry or 'Not Specified',
                    address=address,
                    city=city,
                    state=state,
                    postal_code=postal_code,
                    contact_person=contact_person or username,
                    contact_email=email,
                    contact_phone=contact_phone,
                    is_approved=False,  # PENDING APPROVAL
                )
                
                # Create approval request (sends email to company owner)
                ApprovalWorkflow.create_approval_request(vendor, company)
                
                # Log activity
                ActivityLogger.log_activity(
                    user,
                    'REGISTER',
                    f'Vendor registered: {company_name}. Approval pending.',
                    request
                )
                
                messages.success(
                    request,
                    'Registration successful! Your account has been created but is pending '
                    'approval from the company owner. You will receive an email once your '
                    'account is approved.'
                )
                return redirect('vendor_login')
                
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return render(request, 'vendors/vendor_register.html')
    
    # GET request - show registration form
    # Optionally pass list of companies (just names for reference)
    companies = Company.objects.filter(is_active=True).values_list('name', flat=True)[:50]
    
    context = {
        'companies': companies,  # For reference only
    }
    
    return render(request, 'vendors/vendor_register.html', context)
