"""
Accounts Views
Handles authentication and user dashboard routing
Enhanced with dual-login system for vendors and company owners
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .models import User
from vendors.services import ActivityLogger


def vendor_login(request):
    """Vendor-specific login"""
    if request.user.is_authenticated:
        if request.user.role == 'VENDOR':
            if request.user.is_approved:
                return redirect('vendors:vendor_dashboard')
            else:
                return redirect('vendor_pending')
        else:
            return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.role == 'VENDOR':
            login(request, user)
            ActivityLogger.log_activity(user, 'LOGIN', 'Vendor login', request)
            messages.success(request, f'Welcome back, {user.username}!')
            
            if user.is_approved:
                return redirect('vendors:vendor_dashboard')
            else:
                return redirect('vendor_pending')
        else:
            messages.error(request, 'Invalid credentials or not a vendor account.')
    
    return render(request, 'accounts/vendor_login.html')


def owner_login(request):
    """Company Owner-specific login"""
    if request.user.is_authenticated:
        if request.user.role == 'OWNER':
            return redirect('owner_dashboard')
        else:
            return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.role == 'OWNER':
            login(request, user)
            ActivityLogger.log_activity(user, 'LOGIN', 'Company Owner login', request)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('owner_dashboard')
        else:
            messages.error(request, 'Invalid credentials or not a company owner account.')
    
    return render(request, 'accounts/owner_login.html')


def login_view(request):
    """Generic login - redirects to appropriate login page"""
    return redirect('vendor_login')


def logout_view(request):
    """User logout"""
    if request.user.is_authenticated:
        ActivityLogger.log_activity(request.user, 'LOGOUT', 'User logout', request)
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def dashboard_view(request):
    """
    Route users to appropriate dashboard based on role
    """
    user = request.user
    
    if user.is_vendor():
        if user.is_approved:
            return redirect('vendors:vendor_dashboard')
        else:
            return redirect('vendor_pending')
    elif user.is_owner():
        return redirect('owner_dashboard')
    elif user.is_enterprise():
        return redirect('vendors:enterprise_dashboard')
    elif user.is_admin_user():
        return redirect('admin:index')
    else:
        messages.error(request, 'Invalid user role.')
        return redirect('home')


def vendor_pending(request):
    """
    Page shown to vendors whose accounts are pending approval
    """
    if not request.user.is_authenticated or request.user.role != 'VENDOR':
        return redirect('home')
    
    if request.user.is_approved:
        return redirect('vendors:vendor_dashboard')
    
    return render(request, 'accounts/vendor_pending.html')


def register_view(request):
    """
    Simple registration - kept for backward compatibility
    For vendor registration with company validation, use vendor_register
    """
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        company_name = request.POST.get('company_name')
        role = request.POST.get('role', 'VENDOR')
        
        # Basic validation
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'accounts/register.html')
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role,
            company_name=company_name
        )
        
        ActivityLogger.log_activity(user, 'REGISTER', f'User registered with role: {role}', request)
        
        messages.success(request, 'Registration successful! Please login.')
        return redirect('accounts:login')
    
    return render(request, 'accounts/register.html')


def owner_register(request):
    """
    Owner registration page - similar to vendor registration
    Creates owner account with admin privileges
    """
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        company_name = request.POST.get('company_name')
        registration_no = request.POST.get('registration_no')
        full_name = request.POST.get('full_name', '')
        phone = request.POST.get('phone', '')
        
        # Use registration_no as username
        username = registration_no
        
        # Validation
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/owner_register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'An owner account with this company registration number already exists.')
            return render(request, 'accounts/owner_register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'accounts/owner_register.html')
        
        # Check if company registration number already exists
        from vendors.models import Company
        if Company.objects.filter(registration_no=registration_no).exists():
            messages.error(request, 'Company registration number already exists.')
            return render(request, 'accounts/owner_register.html')
        
        try:
            # Create owner user (username = registration_no)
            user = User.objects.create_user(
                username=username,  # Using registration_no as username
                email=email,
                password=password,
                role='OWNER',
                company_name=company_name,
                phone=phone,
                is_approved=True,  # Owners are auto-approved
                is_staff=True,  # Give staff privileges
                is_superuser=True  # Give superuser privileges
            )
            
            # Create Company record
            Company.objects.create(
                name=company_name,
                registration_no=registration_no,
                owner=user
            )
            
            ActivityLogger.log_activity(user, 'REGISTER', f'Company Owner registered: {company_name} ({registration_no})', request)
            
            messages.success(request, f'Owner account created successfully! Your username is: {username}')
            return redirect('owner_login')
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return render(request, 'accounts/owner_register.html')
    
    return render(request, 'accounts/owner_register.html')



