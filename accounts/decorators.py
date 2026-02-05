"""
Authentication Decorators
Provides role-based access control decorators
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required as django_login_required


def role_required(*allowed_roles):
    """
    Decorator to check if user has one of the allowed roles
    Usage: @role_required('OWNER', 'ADMIN')
    """
    def decorator(view_func):
        @wraps(view_func)
        @django_login_required(login_url='login')
        def wrapper(request, *args, **kwargs):
            if request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('home')
        return wrapper
    return decorator


def owner_required(view_func):
    """
    Decorator to check if user is a company owner
    """
    @wraps(view_func)
    @django_login_required(login_url='owner_login')
    def wrapper(request, *args, **kwargs):
        if request.user.role == 'OWNER':
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, 'Only company owners can access this page.')
            return redirect('home')
    return wrapper


def vendor_required(view_func):
    """
    Decorator to check if user is a vendor
    """
    @wraps(view_func)
    @django_login_required(login_url='vendor_login')
    def wrapper(request, *args, **kwargs):
        if request.user.role == 'VENDOR':
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, 'Only vendors can access this page.')
            return redirect('home')
    return wrapper


def approval_required(view_func):
    """
    Decorator to check if vendor is approved
    Redirects unapproved vendors to pending page
    """
    @wraps(view_func)
    @django_login_required(login_url='vendor_login')
    def wrapper(request, *args, **kwargs):
        if request.user.role == 'VENDOR':
            if not request.user.is_approved:
                messages.warning(request, 'Your account is pending approval from the company owner.')
                return redirect('vendor_pending')
        return view_func(request, *args, **kwargs)
    return wrapper


def vendor_approved_required(view_func):
    """
    Combined decorator: vendor role + approved status
    """
    @wraps(view_func)
    @vendor_required
    @approval_required
    def wrapper(request, *args, **kwargs):
        return view_func(request, *args, **kwargs)
    return wrapper
